"""Place packed, editable CC0 equipment. Supplier units vary across the catalog."""
import bpy
from mathutils import Matrix, Vector


class Catalog:
    def __init__(self, folder):
        with bpy.data.libraries.load(str(folder / 'equipment.blend')) as (src, dst):
            dst.collections = ['Workshop | Poly Haven CC0']
        self.groups = dst.collections[0].children
        self.cache = {}

    def place(self, key, collection, center, size, *, piece='', angle=0, title=None):
        """Fit the whole assembly as one unit, preserving drawer and lid offsets."""
        if (key, piece) not in self.cache:
            parts = [o for o in self.groups[key].objects if piece in o.name]
            coords = [o.matrix_basis @ v.co for o in parts for v in o.data.vertices]
            low, high = [Vector(map(fn, zip(*coords))) for fn in (min, max)]
            self.cache[key, piece] = parts, (low+high)/2, high-low
        parts, mid, span = self.cache[key, piece]
        anchor = bpy.data.objects.new(title or key, None)
        collection.objects.link(anchor)
        anchor.empty_display_size = .04
        anchor.location = center
        anchor.rotation_euler.z = angle
        anchor['asset'] = key
        factors = [d/s for d, s in zip(size, span)]
        fit = Matrix.Diagonal((*factors, 1)) @ Matrix.Translation(-mid)
        for part in parts:
            obj = part.copy()
            collection.objects.link(obj)
            obj.parent = anchor
            obj.matrix_basis = fit @ part.matrix_basis
        return anchor
