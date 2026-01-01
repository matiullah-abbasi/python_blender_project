"""
mushroom.py - Procedural Mushroom Generator

This module creates procedurally generated mushrooms with varied
cap shapes, colors, and stem configurations.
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


class MushroomGenerator(BaseProceduralObject):
    """
    Procedural mushroom generator with varied styles.
    
    Creates stylized mushrooms with:
    - Different cap shapes (dome, flat, pointed)
    - Varied stem configurations
    - Multiple color schemes
    - Optional spots pattern
    
    Attributes:
        cap_style (str): Style of mushroom cap
        color_scheme (str): Color scheme for the cap
        has_spots (bool): Whether cap has spots
        size (float): Base size multiplier
    """
    
    def __init__(self, seed: int = None, cap_style: str = 'dome',
                 color_scheme: str = 'red'):
        """
        Initialize mushroom generator.
        
        Args:
            seed: Random seed
            cap_style: Cap shape ('dome', 'flat', 'pointed', 'wavy')
            color_scheme: Cap color ('red', 'brown', 'purple', 'glowing')
        """
        super().__init__(name="Mushroom", seed=seed)
        self.cap_style = cap_style
        self.color_scheme = color_scheme
        self.has_spots = True
        self.size = 1.0
        self.material_gen = MaterialGenerator(seed=seed)
    
    def _create_cap(self, cap_radius: float, cap_height: float) -> 'bpy.types.Object':
        """
        Create mushroom cap based on style.
        
        Args:
            cap_radius: Radius of the cap
            cap_height: Height of the cap
            
        Returns:
            Blender object for the cap
        """
        if not BPY_AVAILABLE:
            return None
        
        if self.cap_style == 'dome':
            return self._create_dome_cap(cap_radius, cap_height)
        elif self.cap_style == 'flat':
            return self._create_flat_cap(cap_radius, cap_height)
        elif self.cap_style == 'pointed':
            return self._create_pointed_cap(cap_radius, cap_height)
        elif self.cap_style == 'wavy':
            return self._create_wavy_cap(cap_radius, cap_height)
        else:
            return self._create_dome_cap(cap_radius, cap_height)
    
    def _create_dome_cap(self, radius: float, height: float) -> 'bpy.types.Object':
        """Create a dome-shaped mushroom cap."""
        bpy.ops.mesh.primitive_uv_sphere_add(
            radius=radius,
            segments=16,
            ring_count=8,
            location=(0, 0, 0)
        )
        cap = bpy.context.active_object
        cap.name = f"{self.name}_Cap"
        
        # Scale to make dome shape
        cap.scale.z = height / radius * 0.5
        
        # Cut bottom half
        bm = bmesh.new()
        bm.from_mesh(cap.data)
        
        # Remove bottom vertices
        verts_to_remove = [v for v in bm.verts if v.co.z < -0.1]
        bmesh.ops.delete(bm, geom=verts_to_remove, context='VERTS')
        
        bm.to_mesh(cap.data)
        bm.free()
        
        return cap
    
    def _create_flat_cap(self, radius: float, height: float) -> 'bpy.types.Object':
        """Create a flat mushroom cap."""
        bpy.ops.mesh.primitive_cylinder_add(
            radius=radius,
            depth=height * 0.3,
            vertices=24,
            location=(0, 0, 0)
        )
        cap = bpy.context.active_object
        cap.name = f"{self.name}_Cap"
        
        # Curve the top slightly
        bm = bmesh.new()
        bm.from_mesh(cap.data)
        
        for v in bm.verts:
            if v.co.z > 0:
                # Raise center more than edges
                dist = math.sqrt(v.co.x**2 + v.co.y**2)
                lift = (1 - dist / radius) * height * 0.3
                v.co.z += lift
        
        bm.to_mesh(cap.data)
        bm.free()
        
        return cap
    
    def _create_pointed_cap(self, radius: float, height: float) -> 'bpy.types.Object':
        """Create a pointed mushroom cap."""
        bpy.ops.mesh.primitive_cone_add(
            radius1=radius,
            radius2=0.02,
            depth=height,
            vertices=16,
            location=(0, 0, height / 2)
        )
        cap = bpy.context.active_object
        cap.name = f"{self.name}_Cap"
        
        return cap
    
    def _create_wavy_cap(self, radius: float, height: float) -> 'bpy.types.Object':
        """Create a wavy-edged mushroom cap."""
        bpy.ops.mesh.primitive_cylinder_add(
            radius=radius,
            depth=height * 0.4,
            vertices=24,
            location=(0, 0, 0)
        )
        cap = bpy.context.active_object
        cap.name = f"{self.name}_Cap"
        
        bm = bmesh.new()
        bm.from_mesh(cap.data)
        
        for v in bm.verts:
            # Add wavy edge
            angle = math.atan2(v.co.y, v.co.x)
            wave = math.sin(angle * 6) * 0.1 * radius
            
            dist = math.sqrt(v.co.x**2 + v.co.y**2)
            if dist > radius * 0.5:
                v.co.z += wave
            
            # Dome the top
            if v.co.z > 0:
                lift = (1 - (dist / radius)**2) * height * 0.4
                v.co.z += lift
        
        bm.to_mesh(cap.data)
        bm.free()
        
        return cap
    
    def _create_stem(self, stem_height: float, stem_radius: float) -> 'bpy.types.Object':
        """
        Create mushroom stem.
        
        Args:
            stem_height: Height of stem
            stem_radius: Base radius of stem
            
        Returns:
            Blender object for the stem
        """
        if not BPY_AVAILABLE:
            return None
        
        bpy.ops.mesh.primitive_cylinder_add(
            radius=stem_radius,
            depth=stem_height,
            vertices=12,
            location=(0, 0, stem_height / 2)
        )
        stem = bpy.context.active_object
        stem.name = f"{self.name}_Stem"
        
        # Taper and add slight bulge
        bm = bmesh.new()
        bm.from_mesh(stem.data)
        
        for v in bm.verts:
            height_factor = v.co.z / stem_height
            
            # Taper toward top
            taper = 1 - height_factor * 0.3
            
            # Slight bulge at bottom
            bulge = 1 + (1 - height_factor) * 0.2 * (1 - height_factor)
            
            v.co.x *= taper * bulge
            v.co.y *= taper * bulge
            
            # Slight random wobble
            v.co.x += self._random.uniform(-0.01, 0.01) * stem_radius
            v.co.y += self._random.uniform(-0.01, 0.01) * stem_radius
        
        bm.to_mesh(stem.data)
        bm.free()
        
        return stem
    
    def generate(self, size_variation: float = 0.3) -> 'bpy.types.Object':
        """
        Generate a single procedural mushroom.
        
        Args:
            size_variation: Random size variation (0-1)
            
        Returns:
            Parent empty containing the mushroom
        """
        if not BPY_AVAILABLE:
            print("Cannot generate mushroom: bpy not available")
            return None
        
        ProceduralUtils.deselect_all()
        
        # Calculate dimensions with variation
        size_mult = self.size * (1 + self._random.uniform(-size_variation, size_variation))
        cap_radius = 0.3 * size_mult
        cap_height = 0.2 * size_mult
        stem_height = 0.4 * size_mult
        stem_radius = 0.08 * size_mult
        
        # Create parent empty
        bpy.ops.object.empty_add(type='PLAIN_AXES', location=self.position)
        mushroom_parent = bpy.context.active_object
        mushroom_parent.name = f"{self.name}_{self.seed}"
        
        # Create stem
        stem = self._create_stem(stem_height, stem_radius)
        if stem:
            stem.parent = mushroom_parent
            stem_mat = self.material_gen.create_mushroom_stem_material()
            self.assign_material(stem, stem_mat)
            ProceduralUtils.smooth_shade(stem)
            self.created_objects.append(stem)
        
        # Create cap
        cap = self._create_cap(cap_radius, cap_height)
        if cap:
            cap.location.z = stem_height
            cap.parent = mushroom_parent
            cap_mat = self.material_gen.create_mushroom_cap_material(self.color_scheme)
            self.assign_material(cap, cap_mat)
            ProceduralUtils.smooth_shade(cap)
            self.created_objects.append(cap)
        
        # Apply transform
        self.apply_transform(mushroom_parent)
        self.created_objects.append(mushroom_parent)
        
        return mushroom_parent
    
    def generate_multiple(self, count: int, area_center: tuple = (0, 0, 0),
                         area_radius: float = 5.0,
                         cluster_probability: float = 0.4) -> list:
        """
        Generate multiple mushrooms with variations.
        
        Args:
            count: Number of mushroom placements
            area_center: Center of distribution area
            area_radius: Radius of distribution
            cluster_probability: Chance of creating mushroom cluster
            
        Returns:
            List of generated mushroom objects
        """
        if not BPY_AVAILABLE:
            return []
        
        mushrooms = []
        cap_styles = ['dome', 'flat', 'pointed', 'wavy']
        color_schemes = ['red', 'brown', 'purple', 'glowing']
        
        i = 0
        while len(mushrooms) < count:
            # Random position
            pos = self.random_position_in_area(area_center, area_radius)
            
            # Random style and color
            self.cap_style = self.random_choice(cap_styles)
            self.color_scheme = self.random_choice(color_schemes)
            
            # Random size (smaller mushrooms more common)
            self.size = self._random.uniform(0.3, 1.0)
            if self._random.random() < 0.2:  # 20% chance of large mushroom
                self.size = self._random.uniform(1.0, 2.0)
            
            # Cluster or single
            if self._random.random() < cluster_probability:
                # Create cluster of 2-5 mushrooms
                cluster_count = self.random_int(2, 5)
                for j in range(cluster_count):
                    cluster_pos = self.random_position_in_area(pos, 0.5)
                    self.set_transform(position=cluster_pos)
                    
                    # Vary seed for each mushroom
                    self.set_seed(self.seed + i + j)
                    
                    mushroom = self.generate()
                    if mushroom:
                        self.add_to_collection(mushroom, "Mushrooms")
                        mushrooms.append(mushroom)
            else:
                self.set_transform(position=pos)
                self.set_seed(self.seed + i)
                
                mushroom = self.generate()
                if mushroom:
                    self.add_to_collection(mushroom, "Mushrooms")
                    mushrooms.append(mushroom)
            
            i += 1
        
        return mushrooms
