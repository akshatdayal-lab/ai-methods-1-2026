"""End-to-end point cloud pipeline: capture -> points -> clean/register -> mesh -> segment.

Usage:
    python pipeline.py                       # synthetic demo scene
    python pipeline.py --input scan.ply --out out/

Requires: open3d, numpy, scipy, scikit-learn, networkx
"""
import argparse
import os

import networkx as nx
import numpy as np
import open3d as o3d
from scipy.sparse.csgraph import laplacian
from scipy.sparse.linalg import eigsh
from scipy.spatial.transform import Rotation
from sklearn.cluster import KMeans

COLORS = np.random.default_rng(0).random((256, 3))


# ---------------------------------------------------------------- capture / demo
def synthetic_scene(n=40000, seed=0):
    """Floor plane + wall plane + two boxes + a sphere, with noise and outliers."""
    rng = np.random.default_rng(seed)
    parts = []
    k = n // 5
    parts.append(np.c_[rng.uniform(0, 4, k), rng.uniform(0, 4, k), np.zeros(k)])        # floor
    parts.append(np.c_[rng.uniform(0, 4, k), np.zeros(k), rng.uniform(0, 2.5, k)])      # wall
    for cx in (1.0, 2.8):                                                               # boxes
        p = rng.uniform(-0.3, 0.3, (k // 2, 3))
        ax = rng.integers(0, 3, len(p))
        p[np.arange(len(p)), ax] = np.sign(p[np.arange(len(p)), ax]) * 0.3
        parts.append(p + [cx, 2.0, 0.3])
    s = rng.normal(size=(k, 3))
    parts.append(s / np.linalg.norm(s, axis=1, keepdims=True) * 0.35 + [2.0, 3.2, 0.35])  # sphere
    pts = np.vstack(parts) + rng.normal(0, 0.004, (sum(len(p) for p in parts), 3))
    pts = np.vstack([pts, rng.uniform([0, 0, 0], [4, 4, 2.5], (300, 3))])                # outliers
    pcd = o3d.geometry.PointCloud(o3d.utility.Vector3dVector(pts))
    return pcd


# ---------------------------------------------------------------- point cloud
def preprocess(pcd, voxel=None):
    if voxel is None:
        diag = np.linalg.norm(pcd.get_max_bound() - pcd.get_min_bound())
        voxel = diag / 150
    pcd = pcd.voxel_down_sample(voxel)                         # even density, fewer points
    pcd, _ = pcd.remove_statistical_outlier(20, 2.0)           # clean
    pcd.estimate_normals(o3d.geometry.KDTreeSearchParamHybrid(radius=voxel * 3, max_nn=30))
    pcd.orient_normals_consistent_tangent_plane(15)
    return pcd, voxel


# ---------------------------------------------------------------- registration
def icp(source, target, voxel, init=np.eye(4)):
    reg = o3d.pipelines.registration.registration_icp(
        source, target, voxel * 2, init,
        o3d.pipelines.registration.TransformationEstimationPointToPlane())
    return reg.transformation, reg.fitness, reg.inlier_rmse


def average_transforms(transforms):
    """Average rigid transforms: mean translation, quaternion-averaged rotation."""
    T = np.asarray(transforms)
    rot = Rotation.from_matrix(T[:, :3, :3]).mean().as_matrix()
    out = np.eye(4)
    out[:3, :3], out[:3, 3] = rot, T[:, :3, 3].mean(axis=0)
    return out


def register_twice(source, target, voxel):
    """Register A->B and B->A (inverted), then average: 'do it twice and average it out'."""
    T_ab, f1, r1 = icp(source, target, voxel)
    T_ba, f2, r2 = icp(target, source, voxel)
    T = average_transforms([T_ab, np.linalg.inv(T_ba)])
    print(f"  ICP A->B fitness={f1:.3f} rmse={r1:.4f} | B->A fitness={f2:.3f} rmse={r2:.4f}")
    return T


# ---------------------------------------------------------------- meshing
def reconstruct(pcd, voxel):
    radii = o3d.utility.DoubleVector([voxel * 1.5, voxel * 3, voxel * 6])
    bpa = o3d.geometry.TriangleMesh.create_from_point_cloud_ball_pivoting(pcd, radii)

    poisson, dens = o3d.geometry.TriangleMesh.create_from_point_cloud_poisson(pcd, depth=8)
    dens = np.asarray(dens)
    poisson.remove_vertices_by_mask(dens < np.quantile(dens, 0.05))   # trim "balloons"

    alpha = o3d.geometry.TriangleMesh.create_from_point_cloud_alpha_shape(pcd, voxel * 4)
    return {"bpa": bpa, "poisson": poisson, "delaunay_alpha": alpha}


def postprocess(mesh, target_tris=20000):
    mesh = mesh.filter_smooth_taubin(number_of_iterations=10)          # smooth, keeps volume
    if len(mesh.triangles) > target_tris:
        mesh = mesh.simplify_quadric_decimation(target_tris)           # decimate
    mesh.remove_degenerate_triangles()
    mesh.remove_duplicated_vertices()
    mesh.remove_non_manifold_edges()
    mesh.compute_vertex_normals()
    mesh.compute_triangle_normals()
    return mesh


# ---------------------------------------------------------------- mesh graphs
def dual_graph(mesh):
    """Faces are nodes; faces sharing an edge are linked. Weight = angle between normals."""
    tris = np.asarray(mesh.triangles)
    normals = np.asarray(mesh.triangle_normals)
    edge_faces = {}
    for f, t in enumerate(tris):
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            edge_faces.setdefault((min(a, b), max(a, b)), []).append(f)
    G = nx.Graph()
    G.add_nodes_from(range(len(tris)))
    for faces in edge_faces.values():
        if len(faces) == 2:
            i, j = faces
            ang = np.arccos(np.clip(normals[i] @ normals[j], -1, 1))
            G.add_edge(i, j, angle=ang, weight=np.exp(-ang / 0.2))
    return G


# ---------------------------------------------------------------- point segmentation
def ransac_planes(pcd, dist, max_planes=6, min_inliers=500):
    planes, rest = [], pcd
    for _ in range(max_planes):
        if len(rest.points) < min_inliers:
            break
        model, idx = rest.segment_plane(dist, 3, 1000)
        if len(idx) < min_inliers:
            break
        planes.append((model, rest.select_by_index(idx)))
        rest = rest.select_by_index(idx, invert=True)
    return planes, rest


def dbscan(pcd, eps, min_points=10):
    return np.array(pcd.cluster_dbscan(eps=eps, min_points=min_points))   # -1 = noise


def euclidean_clusters(pcd, tol):
    """Region growing by distance tolerance (PCL-style Euclidean clustering)."""
    tree = o3d.geometry.KDTreeFlann(pcd)
    pts = np.asarray(pcd.points)
    labels = -np.ones(len(pts), int)
    cur = 0
    for seed in range(len(pts)):
        if labels[seed] != -1:
            continue
        stack = [seed]
        labels[seed] = cur
        while stack:
            _, idx, _ = tree.search_radius_vector_3d(pts[stack.pop()], tol)
            for j in idx:
                if labels[j] == -1:
                    labels[j] = cur
                    stack.append(j)
        cur += 1
    return labels


# ---------------------------------------------------------------- mesh segmentation
def planar_regions(mesh, G, max_angle_deg=10):
    """Region-grow over the dual graph while face normals stay within tolerance."""
    normals = np.asarray(mesh.triangle_normals)
    labels = -np.ones(len(normals), int)
    cos_t = np.cos(np.radians(max_angle_deg))
    cur = 0
    for seed in range(len(normals)):
        if labels[seed] != -1:
            continue
        ref = normals[seed]
        labels[seed] = cur
        stack = [seed]
        while stack:
            f = stack.pop()
            for g in G.neighbors(f):
                if labels[g] == -1 and normals[g] @ ref > cos_t:
                    labels[g] = cur
                    stack.append(g)
        cur += 1
    return labels


def merge_small(G, labels, min_size=50):
    """Absorb regions smaller than min_size into the neighbouring region they share most edges with."""
    labels = labels.copy()
    for _ in range(10):
        sizes = np.bincount(labels)
        small = np.where(sizes[labels] < min_size)[0]
        if len(small) == 0:
            break
        for f in small:
            nb = [labels[g] for g in G.neighbors(f) if sizes[labels[g]] >= min_size]
            if nb:
                labels[f] = max(set(nb), key=nb.count)
    _, labels = np.unique(labels, return_inverse=True)
    return labels


def face_curvature(mesh, G):
    """Per-face 'curvature' = mean dihedral angle to neighbouring faces."""
    return np.array([np.mean([G[f][g]["angle"] for g in G.neighbors(f)]) if G.degree(f) else 0
                     for f in G.nodes])


def watershed(mesh, G, curv):
    """Flood from curvature minima; each face flows downhill to a basin."""
    labels = -np.ones(len(curv), int)
    for f in np.argsort(curv):
        nbrs = [g for g in G.neighbors(f) if labels[g] != -1]
        if nbrs:
            labels[f] = labels[min(nbrs, key=lambda g: curv[g])]
        else:
            labels[f] = f                                     # new basin (local minimum)
    _, labels = np.unique(labels, return_inverse=True)
    return labels


def spectral(G, k=6):
    """Embed faces with low eigenvectors of the dual-graph Laplacian, then k-means."""
    A = nx.to_scipy_sparse_array(G, weight="weight", format="csr").astype(float)
    L = laplacian(A, normed=True)
    _, vecs = eigsh(L, k=k + 1, sigma=-1e-3, which="LM")
    return KMeans(k, n_init=10, random_state=0).fit_predict(vecs[:, 1:])


def colour_mesh_faces(mesh, labels):
    """Open3D colours vertices, so split faces apart to show face labels."""
    V, T = np.asarray(mesh.vertices), np.asarray(mesh.triangles)
    out = o3d.geometry.TriangleMesh(o3d.utility.Vector3dVector(V[T].reshape(-1, 3)),
                                    o3d.utility.Vector3iVector(np.arange(len(T) * 3).reshape(-1, 3)))
    out.vertex_colors = o3d.utility.Vector3dVector(np.repeat(COLORS[labels % 256], 3, axis=0))
    return out


def colour_points(pcd, labels):
    c = COLORS[labels % 256]
    c[labels < 0] = 0
    pcd.colors = o3d.utility.Vector3dVector(c)
    return pcd


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", help="point cloud file (.ply/.pcd/.xyz)")
    ap.add_argument("--out", default="pointcloud_out")
    ap.add_argument("--voxel", type=float)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    save = lambda name, g: (o3d.io.write_point_cloud if isinstance(g, o3d.geometry.PointCloud)
                            else o3d.io.write_triangle_mesh)(os.path.join(args.out, name), g)

    raw = o3d.io.read_point_cloud(args.input) if args.input else synthetic_scene()
    print(f"[1] capture: {len(raw.points)} points")

    pcd, voxel = preprocess(raw, args.voxel)
    print(f"[2] point cloud: {len(pcd.points)} points after voxel={voxel:.4f}, outliers removed, normals")

    # Registration demo: misalign a copy, then recover it twice and average.
    moved = pcd.random_down_sample(0.7)                  # a second "scan": different samples + noise
    moved.points = o3d.utility.Vector3dVector(
        np.asarray(moved.points) + np.random.default_rng(1).normal(0, voxel * 0.1, (len(moved.points), 3)))
    T_true = np.eye(4)
    T_true[:3, :3] = Rotation.from_euler("z", 3, degrees=True).as_matrix()
    T_true[:3, 3] = [voxel, -voxel, 0]
    moved.transform(T_true)
    T = register_twice(moved, pcd, voxel)
    err_t = np.linalg.norm((T @ T_true)[:3, 3])
    err_r = np.degrees(Rotation.from_matrix((T @ T_true)[:3, :3]).magnitude())
    print(f"[3] register: residual after averaging = {err_t:.5f} translation, {err_r:.3f} deg rotation")

    meshes = reconstruct(pcd, voxel)
    for name, m in meshes.items():
        print(f"[4] mesh {name}: {len(m.triangles)} triangles")
        save(f"mesh_{name}.ply", m)
    mesh = postprocess(meshes["poisson"])
    save("mesh_poisson_clean.ply", mesh)
    print(f"    poisson after smooth+decimate: {len(mesh.triangles)} triangles")

    planes, rest = ransac_planes(pcd, dist=voxel * 1.5)
    print(f"[5] RANSAC: {len(planes)} planes, {len(rest.points)} remaining points")
    db = dbscan(rest, eps=voxel * 2.5)
    print(f"    DBSCAN: {db.max() + 1} clusters, {np.sum(db < 0)} noise")
    eu = euclidean_clusters(rest, voxel * 2.5)
    print(f"    Euclidean: {eu.max() + 1} clusters")
    save("seg_dbscan.ply", colour_points(o3d.geometry.PointCloud(rest), db))

    G = dual_graph(mesh)
    print(f"[6] dual graph: {G.number_of_nodes()} faces, {G.number_of_edges()} adjacencies, "
          f"{nx.number_connected_components(G)} components")
    pl = merge_small(G, planar_regions(mesh, G))
    curv = face_curvature(mesh, G)
    for _ in range(3):                                   # smooth curvature -> fewer spurious minima
        curv = np.array([np.mean([curv[f]] + [curv[g] for g in G.neighbors(f)]) for f in G.nodes])
    ws = merge_small(G, watershed(mesh, G, curv))
    sp = spectral(G)
    print(f"    planar regions={pl.max() + 1}  watershed basins={ws.max() + 1}  spectral k={sp.max() + 1}")
    for name, lab in (("planar", pl), ("watershed", ws), ("spectral", sp)):
        save(f"seg_mesh_{name}.ply", colour_mesh_faces(mesh, lab))
    print(f"done -> {args.out}/")


if __name__ == "__main__":
    main()
