"""
grass.py - Procedural Grass Generator

This module creates procedurally generated grass patches
using simple blade geometry with variations.
"""

import math
import random

try:
    import bpy  # type: ignore
    import bmesh # type: ignore
    from mathutils import Vector, Matrix  # type: ignore
    BPY_AVAILABLE = True
except ImportError:
    BPY_AVAILABLE = False

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.base_object import BaseProceduralObject, ProceduralUtils
from core.materials import MaterialGenerator


class GrassGenerator(BaseProceduralObject):
    """
    Procedural grass generator for ground cover.
    
    Creates grass patches with:
    - Multiple blade instances
    - Random height and bend variations
    - Wind animation support
    
    Attributes:
        blade_height (float): Base blade height
        blade_width (float): Blade width at base
        density (int): Number of blades per patch
    """
    
    def __init__(self, seed: int | None = None):
        """
        Initialize grass generator.
        
        Args:
            seed: Random seed
        """
        super().__init__(name="Grass", seed=seed)
        self.blade_height = 0.3
        self.blade_width = 0.02
        self.density = 20
        self.material_gen = MaterialGenerator(seed=seed)
    
    def _create_grass_blade(self, position: tuple, height: float, 
                            bend: float) -> 'bpy.types.Object':
        """
        Create a single grass blade.
        
        Args:
            position: Base position
            height: Blade height
            bend: Amount of bend (0-1)
            
        Returns:
            Blender object
        """
        if not BPY_AVAILABLE:
            return None
        
        # Create a simple plane that will be the blade
        verts = [
            Vector((-self.blade_width/2, 0, 0)),
            Vector((self.blade_width/2, 0, 0)),
            Vector((self.blade_width/3, 0, height * 0.5)),
            Vector((-self.blade_width/3, 0, height * 0.5)),
            Vector((0, bend * height * 0.3, height)),
        ]
        
        faces = [
            (0, 1, 2, 3),
            (3, 2, 4),
        ]
        
        mesh = bpy.data.meshes.new(f"{self.name}_Blade")
        mesh.from_pydata(verts, [], faces)
        mesh.update()
        
        blade = bpy.data.objects.new(f"{self.name}_Blade", mesh)
        bpy.context.collection.objects.link(blade)
        blade.location = position
        
        return blade
    
    def _create_grass_patch(self, center: tuple, radius: float, 
                            blade_count: int) -> list:
        """
        Create a circular patch of grass.
        
        Args:
            center: Center position
            radius: Patch radius
            blade_count: Number of blades
            
        Returns:
            List of blade objects
        """
        if not BPY_AVAILABLE:
            return []
        
        blades = []
        
        for i in range(blade_count):
            # Random position within patch
            angle = self._random.uniform(0, 2 * math.pi)
            dist = self._random.uniform(0, radius)
            
            pos = (
                center[0] + math.cos(angle) * dist,
                center[1] + math.sin(angle) * dist,
                center[2]
            )
            
            # Random height and bend
            height = self.blade_height * self._random.uniform(0.5, 1.5)
            bend = self._random.uniform(0.1, 0.5)
            
            blade = self._create_grass_blade(pos, height, bend)
            
            if blade:
                # Random rotation
                blade.rotation_euler.z = self._random.uniform(0, 2 * math.pi)
                blades.append(blade)
        
        return blades
    
    def generate(self, patch_radius: float = 0.5, 
                 blade_count: int | None = None) -> 'bpy.types.Object':
        """
        Generate a grass patch.
        
        Args:
            patch_radius: Radius of the patch
            blade_count: Number of blades (None uses density)
            
        Returns:
            Parent empty containing grass blades
        """
        if not BPY_AVAILABLE:
            print("Cannot generate grass: bpy not available")
            return None
        
        ProceduralUtils.deselect_all()
        
        if blade_count is None:
            blade_count = self.density
        
        # Create parent empty
        bpy.ops.object.empty_add(type='PLAIN_AXES', location=self.position)
        grass_parent = bpy.context.active_object
        grass_parent.name = f"{self.name}_Patch_{self.seed}"
        
        # Create blades
        blades = self._create_grass_patch(self.position, patch_radius, blade_count)
        
        # Apply material and parent
        grass_mat = self.material_gen.create_grass_material()
        
        for blade in blades:
            blade.parent = grass_parent
            self.assign_material(blade, grass_mat)
            self.created_objects.append(blade)
        
        self.created_objects.append(grass_parent)
        return grass_parent
    
    def generate_multiple(self, count: int, area_center: tuple = (0, 0, 0),
                         area_radius: float = 10.0) -> list:
        """
        Generate multiple grass patches.
        
        Args:
            count: Number of patches
            area_center: Center of distribution
            area_radius: Distribution radius
            
        Returns:
            List of grass patch parent objects
        """
        if not BPY_AVAILABLE:
            return []
        
        patches = []
        
        for i in range(count):
            pos = self.random_position_in_area(area_center, area_radius)
            self.set_transform(position=pos)
            self.set_seed(self.seed + i)
            
            # Vary patch parameters
            self.density = self.random_int(10, 30)
            patch_radius = self._random.uniform(0.3, 0.8)
            
            patch = self.generate(patch_radius=patch_radius)
            
            if patch:
                self.add_to_collection(patch, "Grass")
                patches.append(patch)
        
        return patches
