"""
TERMITE | SURVEY  -  reads the Rhino model (shared by Termite Area and Termite Fire Escape)

Reads the active Rhino document by layer, so you never have to "Set multiple curves":
  ROOM::<Type>  closed planar curves  -> rooms, the sublayer name is the room type
  DOOR          points (or curves / blocks: their centre is used)
  EXIT          points (or curves / blocks)
The object name is used as the room name (optional).

Grasshopper Python script component (Rhino 8 Script/Python 3, or Rhino 7 GhPython).
INPUTS
  refresh      bool / Timer   anything that changes re-runs the read (wire a Timer for "live")
  room_layer   str            default "ROOM"
  door_layer   str            default "DOOR"
  exit_layer   str            default "EXIT"
OUTPUTS
  rooms        list of Curve  room outlines
  room_types   list of str
  room_names   list of str
  room_floors  list of float  floor elevation (lowest Z of each outline, in model units)
  doors        list of Point3d
  exits        list of Point3d
  unit_scale   float          metres per model unit (1.0 for metres, 0.001 for mm)
  log          str
"""
import Rhino
import Rhino.Geometry as rg


def _centre(geo):
    if isinstance(geo, rg.Point):
        return geo.Location
    if isinstance(geo, rg.Curve):
        return geo.GetBoundingBox(True).Center
    bb = geo.GetBoundingBox(True)
    return bb.Center if bb.IsValid else None


def _point_of(obj):
    if isinstance(obj, Rhino.DocObjects.InstanceObject):
        return obj.InsertionPoint
    return _centre(obj.Geometry)


def read_model(doc, room_root, door_root, exit_root):
    rooms, types, names, floors, doors, exits, notes = [], [], [], [], [], [], []
    tol = doc.ModelAbsoluteTolerance
    room_root_l, door_l, exit_l = room_root.lower(), door_root.lower(), exit_root.lower()
    counter = {}

    for obj in doc.Objects:
        if obj.IsDeleted or not obj.Visible:
            continue
        layer = doc.Layers[obj.Attributes.LayerIndex]
        if not layer.IsVisible:
            continue
        path = layer.FullPath
        path_l = path.lower()

        if path_l == room_root_l or path_l.startswith(room_root_l + "::"):
            crv = obj.Geometry
            if not isinstance(crv, rg.Curve):
                continue
            if not crv.IsClosed or not crv.IsPlanar(tol):
                notes.append("Skipped an open or non-planar curve on " + path)
                continue
            rtype = path.split("::")[-1] if "::" in path else (obj.Attributes.Name or "Unassigned")
            counter[rtype] = counter.get(rtype, 0) + 1
            name = obj.Attributes.Name or "%s %d" % (rtype, counter[rtype])
            rooms.append(crv.DuplicateCurve())
            types.append(rtype)
            names.append(name)
            floors.append(round(crv.GetBoundingBox(True).Min.Z, 3))
        elif path_l.split("::")[0] in (door_l, exit_l):  # DOOR, EXIT or their sublayers
            pt = _point_of(obj)
            if pt is None:
                continue
            (doors if path_l.split("::")[0] == door_l else exits).append(pt)

    scale = Rhino.RhinoMath.UnitScale(doc.ModelUnitSystem, Rhino.UnitSystem.Meters)
    notes.insert(0, "%d rooms, %d doors, %d exits, %d floor(s), units: %s" % (
        len(rooms), len(doors), len(exits), len(set(floors)), doc.ModelUnitSystem))
    return rooms, types, names, floors, doors, exits, scale, "\n".join(notes)


NAME = "Survey"
try:
    ghenv.Component.NickName = NAME
except Exception:
    pass

_doc = Rhino.RhinoDoc.ActiveDoc
rooms, room_types, room_names, room_floors, doors, exits, unit_scale, log = read_model(
    _doc,
    globals().get("room_layer") or "ROOM",
    globals().get("door_layer") or "DOOR",
    globals().get("exit_layer") or "EXIT",
)
