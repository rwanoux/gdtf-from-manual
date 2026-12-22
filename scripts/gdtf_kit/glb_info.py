"""Read the JSON chunk of a .glb: vertex count, GDTF bounding box, rule violations.

Shared by check_models.py and models_xml.py.
"""
import json
import struct

GL_FLOAT = 5126


def read_gltf_json(path):
    data = path.read_bytes()
    magic, _version, _length = struct.unpack_from("<4sII", data, 0)
    if magic != b"glTF":
        raise ValueError(f"{path}: not a GLB file")
    chunk_length, chunk_type = struct.unpack_from("<I4s", data, 12)
    if chunk_type != b"JSON":
        raise ValueError(f"{path}: first chunk is not JSON")
    return json.loads(data[20:20 + chunk_length])


def structure_problems(gltf):
    problems = []
    if gltf.get("extensionsUsed"):
        problems.append(f"extensions used: {gltf['extensionsUsed']}")
    scenes, nodes = len(gltf.get("scenes", [])), len(gltf.get("nodes", []))
    if scenes != 1 or nodes != 1:
        problems.append(f"{scenes} scenes / {nodes} nodes, expected 1 / 1")
    return problems


def mesh_summary(path):
    """Vertex count, GDTF bounding box (glTF +Y up -> GDTF +Z up) and rule violations.

    The box comes from the POSITION accessor min / max, mandatory in glTF 2.0.
    """
    gltf = read_gltf_json(path)
    problems = structure_problems(gltf)
    accessors = gltf["accessors"]
    count, lows, highs = 0, [], []
    for primitive in (p for mesh in gltf["meshes"] for p in mesh["primitives"]):
        for name, index in primitive["attributes"].items():
            if accessors[index]["componentType"] != GL_FLOAT:
                problems.append(f"attribute {name} is not GL_FLOAT")
        position = accessors[primitive["attributes"]["POSITION"]]
        count += position["count"]
        lows.append(position["min"])
        highs.append(position["max"])
    lo = [min(v[i] for v in lows) for i in range(3)]
    hi = [max(v[i] for v in highs) for i in range(3)]
    box = ((lo[0], -hi[2], lo[1]), (hi[0], -lo[2], hi[1]))  # glTF (x, y, z) -> GDTF (x, -z, y)
    return count, box, problems
