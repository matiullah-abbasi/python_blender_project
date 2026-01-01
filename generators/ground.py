"""
ground.py - Procedural Ground/Terrain Generator

This module creates the ground plane with procedural displacement
and material for the forest floor.
"""

import math
import random

try:
    import bpy
    import bmesh
    from mathutils import Vector
    BPY_AVAILABLE = True
except ImportError:
    BPY_AVAILABLE = False

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.base_object import BaseProceduralObject, ProceduralUtils
from core.materials import MaterialGenerator


class GroundGenerator(BaseProceduralObject):
    """
    Procedural ground/terrain generator.
    
    Creates ground plane with:
    - Procedural height displacement
    - Multiple subdivision levels
    - Natural-looking material
    
    Attributes:
        size (float): Size of the ground plane
        subdivisions (int): Grid subdivisions for detail
        displacement_scale (float): Height variation scale
    """
    
    def __init__(self, seed: int = None):
        """
        Initialize ground generator.
        
        Args:
            seed: Random seed
        """
        super().__init__(name="Ground", seed=seed)
        self.size = 30.0
        self.subdivisions = 50
        self.displacement_scale = 0.5
        self.material_gen = MaterialGenerator(seed=seed)
    
    def _apply_terrain_displacement(self, obj) -> None:
        """
        Apply procedural height displacement to ground.
        
        Uses multiple noise octaves for natural terrain.
        
        Args:
            obj: Blender mesh object
        """
        if not BPY_AVAILABLE:
            return
        
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        
        for v in bm.verts:
            # Multi-octave noise for natural terrain
            x, y = v.co.x, v.co.y
            
            # Large scale hills
            height = ProceduralUtils.noise_3d(x * 0.1, y * 0.1, 0, scale=1.0) * 1.0
            
            # Medium detail
            height += ProceduralUtils.noise_3d(x * 0.3, y * 0.3, 0, scale=1.0) * 0.3
            
            # Small detail bumps
            height += ProceduralUtils.noise_3d(x * 0.8, y * 0.8, 0, scale=1.0) * 0.1
            
            # Add random variation
            height += self._random.uniform(-0.05, 0.05)
            
            v.co.z = height * self.displacement_scale
            
            # Create slight depression in center (clearing)
            dist_from_center = math.sqrt(x**2 + y**2)
            if dist_from_center < self.size * 0.2:
                clearing_factor = 1 - (dist_from_center / (self.size * 0.2))
                v.co.z -= clearing_factor * 0.3
        
        bm.to_mesh(obj.data)
        bm.free()
        
        # Normals are calculated automatically in Blender 4.1+
        obj.data.update()
    
    def generate(self) -> 'bpy.types.Object':
        """
        Generate the ground plane.
        
        Returns:
            Blender ground object
        """
        if not BPY_AVAILABLE:
            print("Cannot generate ground: bpy not available")
            return None
        
        ProceduralUtils.deselect_all()
        
        # Create subdivided plane
        bpy.ops.mesh.primitive_plane_add(
            size=self.size,
            location=self.position
        )
        ground = bpy.context.active_object
        ground.name = f"{self.name}_{self.seed}"
        
        # Subdivide for detail
        bpy.context.view_layer.objects.active = ground
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.subdivide(number_cuts=self.subdivisions)
        bpy.ops.object.mode_set(mode='OBJECT')
        
        # Apply terrain displacement
        self._apply_terrain_displacement(ground)
        
        # Apply material
        ground_mat = self.material_gen.create_ground_material()
        self.assign_material(ground, ground_mat)
        
        ProceduralUtils.smooth_shade(ground)
        
        self.created_objects.append(ground)
        self.add_to_collection(ground, "Environment")
        
        return ground
    
    def generate_multiple(self, count: int, area_center: tuple = (0, 0, 0),
                         area_radius: float = 10.0) -> list:
        """
        Generate multiple ground tiles (for larger scenes).
        
        Args:
            count: Number of ground tiles
            area_center: Center position
            area_radius: Not used (tiles arranged in grid)
            
        Returns:
            List of ground objects
        """
        if not BPY_AVAILABLE:
            return []
        
        # For ground, typically just one is needed
        # But support multiple tiles for very large scenes
        grounds = []
        
        tiles_per_row = int(math.sqrt(count))
        tile_size = self.size
        
        for i in range(count):
            row = i // tiles_per_row
            col = i % tiles_per_row
            
            offset_x = (col - tiles_per_row / 2) * tile_size
            offset_y = (row - tiles_per_row / 2) * tile_size
            
            pos = (
                area_center[0] + offset_x,
                area_center[1] + offset_y,
                area_center[2]
            )
            
            self.set_transform(position=pos)
            self.set_seed(self.seed + i)
            
            ground = self.generate()
            if ground:
                grounds.append(ground)
        
        return grounds
