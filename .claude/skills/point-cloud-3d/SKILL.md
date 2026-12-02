---
name: point-cloud-3d
description: 3D point cloud pipeline for computational design (class of 2 Dec 2026) — capture (LiDAR, photogrammetry, Gaussian splatting), point cloud processing (downsampling, normals), cleaning and registration (ICP), surface reconstruction to a mesh (ball pivoting, Poisson, Delaunay/alpha), mesh smoothing and decimation, mesh graphs (dual graph, clustering on graphs), and segmentation of point clouds (RANSAC, Euclidean, DBSCAN, semantic, instance) and meshes (planar regions, curvature and watershed, spectral, parts). Use when the user works with .ply/.pcd/.xyz/.las/.obj/.e57 scans, asks about scanning a building, site or object, or wants to turn points into a mesh or segment a scan.
---

# 3D Point Clouds: capture → points → clean and register → mesh → segment

Class notes from Computational Design, 2 Dec 2026. Use this skill to explain the concepts and
to write working code. The main library is **Open3D** (`pip install open3d`). The repo
already has `numpy`, `scipy`, `scikit-learn` and `networkx`, which are enough for the
graph and spectral steps.

```
CAPTURE ──► POINT CLOUD ──► CLEAN + REGISTER ──► MESH ──► SEGMENT
LiDAR       unordered        outliers, ICP       ball pivot   RANSAC / DBSCAN
photogram.  downsample       (run twice, avg)    Poisson      planar / curvature
splats      normals                              Delaunay     spectral / parts
```

`scripts/pipeline.py` runs every stage end to end on a `.ply` file. With no input file, it
builds a synthetic scene so the code can be tested without a scan:

```bash
python .claude/skills/point-cloud-3d/scripts/pipeline.py --input scan.ply --out out/
```

---

## 1. Capture: three ways

| Method | How it works | Strengths | Weaknesses |
|---|---|---|---|
| **LiDAR** | Times laser pulses (time of flight / phase shift) | Accurate at **long range**, **works in the dark**, gives a **true metric distance** for every point | **Expensive**. Also struggles with glass, mirrors and very dark surfaces |
| **Photogrammetry** | **Triangulation**: matches features across overlapping photos (SfM, then MVS) | Cheap (any camera) and gives colour/texture | Needs light, texture and overlap. Scale is unknown until you add a known measurement or GCPs. Fails on blank walls and glass |
| **Gaussian splatting** | Optimises a set of 3D Gaussians to re-render the photos | Photoreal novel views | **Not preferred** for design work: no clean geometry or surface, the "points" are blobs rather than surface samples, and measurements are unreliable |

Rule of thumb: use LiDAR when accuracy and scale matter (as-built surveys, sites),
photogrammetry for objects and textured facades, and splats only for visualisation.

## 2. The point cloud

- **An unordered set of samples** `{(x, y, z, [r, g, b], [nx, ny, nz])}`. It has no
  connectivity and no order, so any operation has to search for neighbours (KD-tree).
- **Bad with glass** (and mirrors and water). The beam passes through or reflects, so you
  get holes or "ghost" points behind the glass.
- **Even density with far fewer points**: **voxel downsampling** keeps one point per voxel.
  Raw scans are very dense near the scanner and sparse far away. Downsampling evens this
  out and speeds up every later step.
- **Normals from neighbours**: fit a plane (PCA) to the k nearest neighbours of each point.
  The eigenvector with the smallest eigenvalue is the normal, and the ratio of the smallest
  eigenvalue to the sum is a cheap **curvature** estimate. Then orient the normals
  consistently, which Poisson reconstruction needs.

```python
import open3d as o3d
pcd = o3d.io.read_point_cloud("scan.ply")
pcd = pcd.voxel_down_sample(voxel_size=0.02)                 # even density, fewer points
pcd.estimate_normals(o3d.geometry.KDTreeSearchParamHybrid(radius=0.05, max_nn=30))
pcd.orient_normals_consistent_tangent_plane(k=15)
```

## 3. Clean and register

**Clean** by removing noise and stray points:
```python
pcd, _ = pcd.remove_statistical_outlier(nb_neighbors=20, std_ratio=2.0)
pcd, _ = pcd.remove_radius_outlier(nb_points=16, radius=0.05)
```

**Register** means **alignment**: bringing several scans (stations, or photo sets) into one
coordinate system.
1. **Global / coarse**: FPFH features with RANSAC (or picked point pairs).
2. **Local / fine**: **ICP** (Iterative Closest Point) refines the transform.
3. **You can do it twice and average it out**: register A→B and B→A (or run ICP from two
   initialisations), invert one, and average the transforms. Check the **fitness** and
   **RMSE** of each run. After alignment, overlapping regions can also be averaged or
   downsampled to merge duplicate points.

```python
reg = o3d.pipelines.registration.registration_icp(
    source, target, max_correspondence_distance=0.05, init=T_init,
    estimation_method=o3d.pipelines.registration.TransformationEstimationPointToPlane())
print(reg.fitness, reg.inlier_rmse); source.transform(reg.transformation)
```
`pipeline.py` has `register_twice()` and `average_transforms()`, which average the translations and the
rotations through quaternions.

## 4. Mesh: surface reconstruction

Once you have points, **surface reconstruction** turns them into a mesh.

| Method | Idea | Use when |
|---|---|---|
| **Ball pivoting (BPA)** | Rolls a ball of radius r over the points. Every 3 points it touches become a triangle | Dense, even clouds. Keeps the real data but leaves holes where points are sparse |
| **Poisson** | Solves for an implicit indicator function whose gradient matches the oriented normals, then extracts the isosurface | Noisy scans where you need a **watertight** surface. Needs good normals. Trim low-density "balloon" areas |
| **Delaunay** (and alpha shapes) | Delaunay triangulation / tetrahedralisation of the points. An alpha shape keeps simplices smaller than α | 2.5D terrain (Delaunay on XY) or quick hulls. Fast, but sensitive to noise |

```python
radii = o3d.utility.DoubleVector([0.02, 0.04])
bpa  = o3d.geometry.TriangleMesh.create_from_point_cloud_ball_pivoting(pcd, radii)
mesh, dens = o3d.geometry.TriangleMesh.create_from_point_cloud_poisson(pcd, depth=9)
alpha = o3d.geometry.TriangleMesh.create_from_point_cloud_alpha_shape(pcd, alpha=0.05)
```

**Post-processing:**
- **Smoothing**: Laplacian smoothing (shrinks the mesh) or **Taubin** smoothing (λ/μ, keeps the volume).
  `mesh.filter_smooth_taubin(number_of_iterations=10)`
- **Decimation**: reduce the triangle count while keeping the shape (quadric error metric).
  `mesh.simplify_quadric_decimation(target_number_of_triangles=20000)`
- Clean up with `remove_degenerate_triangles()`, `remove_duplicated_vertices()` and
  `remove_non_manifold_edges()`.

## 5. Mesh as a graph

- **Primal graph**: the vertices are nodes and the edges are mesh edges.
- **Dual graph**: each **face is a node**, and two nodes are connected when the faces share
  an edge. The edge weight can be the dihedral angle or normal difference, so sharp creases
  give weak links. Most mesh segmentation is **clustering on this dual graph**.
- **Stripping**: ordering the faces into triangle strips (a walk through the dual graph)
  for efficient storage and rendering. Peeling or stripping a mesh face by face is the same
  dual-graph traversal.
- **Clustering on graphs**: connected components, region growing (BFS with a threshold),
  min-cut, or spectral clustering on the graph Laplacian. `pipeline.py` builds the
  dual graph with `networkx`.

## 6. Segmentation

**Segmentation means splitting a point cloud (or mesh) into categories or parts.**

### Point clouds
| Method | What it finds | Notes |
|---|---|---|
| **RANSAC** | Geometric primitives (planes, cylinders, spheres) | Repeatedly fit a plane to 3 random points and keep the plane with most inliers. Run it repeatedly, removing inliers each time, to peel off floor, walls and ceiling |
| **Euclidean clustering** | Separate objects split by gaps | Region growing within a distance tolerance (PCL style) |
| **DBSCAN** | Density-based clusters plus noise | `eps` = neighbourhood radius, `min_points`. No need to set the number of clusters. Label −1 = noise |
| **Semantic** | A class **per point** (wall, floor, chair…) | Learned (PointNet/PointNet++, KPConv, Point Transformer). Every chair gets the same label |
| **Instance** | A separate ID **per object** (chair 1, chair 2) | Semantic segmentation followed by clustering (often DBSCAN) inside each class, or a direct instance network |

```python
plane, inliers = pcd.segment_plane(distance_threshold=0.01, ransac_n=3, num_iterations=1000)
rest = pcd.select_by_index(inliers, invert=True)
labels = np.array(rest.cluster_dbscan(eps=0.05, min_points=10))
```

### Meshes: four ways
1. **Planar regions**: region-grow over the dual graph while the face normals stay within
   an angle tolerance. Good for architecture (walls, slabs, facets).
2. **Curvature and watershed**: compute the per-vertex curvature, treat it as a height
   field, and "flood" from the minima. Basins become segments and the boundaries fall on
   high-curvature ridges and creases.
3. **Spectral**: build the Laplacian of the (dual) graph and embed the faces with its first
   k eigenvectors (Fiedler vector = best 2-way cut), then run k-means. Gives smooth,
   balanced parts.
   (`pipeline.py` uses `merge_small()` to absorb tiny regions after planar and watershed segmentation, which otherwise over-segment.)
4. **Parts**: semantic part segmentation (seat, legs, back). Based on the minima rule
   (cut along concave creases), shape diameter function, or learned part models.

## Workflow checklist for Claude
1. Ask, or infer from the file, about the capture method and the units. Photogrammetry
   needs a scale reference.
2. Inspect it: point count, bounding box, whether it has colours and normals.
3. Downsample (voxel ≈ 1/100 of the bounding box diagonal is a good start), remove outliers, estimate normals.
4. Register if there is more than one scan: coarse alignment, then ICP, then check fitness and RMSE.
   Run it twice and average when the results disagree.
5. Reconstruct: Poisson for watertight output, BPA for faithful output, Delaunay for terrain.
   Then smooth (Taubin) and decimate.
6. Segment: RANSAC planes first for buildings, then DBSCAN on the remaining points. For meshes,
   pick planar, watershed, spectral or parts depending on the goal.
7. Save `.ply` / `.obj` outputs and give each segment a colour so the results can be checked visually.

Parameter scales (voxel, `eps`, `distance_threshold`, BPA radii) all depend on point
spacing, so derive them from the average nearest-neighbour distance:
`np.mean(pcd.compute_nearest_neighbor_distance())`.
