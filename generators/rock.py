"""
rock.py - Procedural Rock Generator

This module creates procedurally generated rocks with random
shapes, sizes, and surface details.
"""

import math
import random

try:
    import bpy
    import bmesh
    from mathutils import Vector, noise
    BPY_AVAILABLE = True
except ImportError:
    BPY_AVAILABLE = False

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.base_object import BaseProceduralObject, ProceduralUtils
from core.materials import MaterialGenerator


class RockGenerator(BaseProceduralObject):
    """
    Procedural rock generator with randomized geometry.
    
    Creates organic-looking rocks by:
    - Starting with icosphere base
    - Applying random vertex displacement
    - Adding surface noise for detail
    - Applying procedural materials
    
    Attributes:
        base_size (float): Base radius of rocks
        detail_level (int): Subdivision level for detail
        displacement_strength (float): Strength of vertex displacement
        rock_type (str): Type of rock material
    """
    
    def __init__(self, seed: int = None, rock_type: str = 'granite'):
        """
        Initialize the rock generator.
        
        Args:
            seed: Random seed for reproducible rocks
            rock_type: Material type ('granite', 'moss_covered', 'dark')
        """
        super().__init__(name="Rock", seed=seed)
        self.rock_type = rock_type
        self.material_gen = MaterialGenerator(seed=seed)
        
        # Default parameters
        self.base_size = 0.5
        self.detail_level = 2
        self.displacement_strength = 0.3
    
    def _apply_rock_displacement(self, obj, strength: float) -> None:
        """
        Apply random displacement to rock vertices.
        
        Creates organic, irregular rock shapes.
        
        Args:
            obj: Blender mesh object
            strength: Displacement strength multiplier
        """
        if not BPY_AVAILABLE:
            return
        
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        
        # Apply random displacement to each vertex
        for v in bm.verts:
            # Base random displacement
            displacement = Vector((
                self._random.uniform(-1, 1),
                self._random.uniform(-1, 1),
                self._random.uniform(-1, 1)
            ))
            
            # Scale by vertex distance from center (more displacement on surface)
            dist = v.co.length
            displacement *= strength * dist
            
            # Apply noise-based modulation for more natural look
            noise_val = ProceduralUtils.noise_3d(v.co.x * 3, v.co.y * 3, v.co.z * 3)
            displacement *= (1 + noise_val * 0.5)
            
            v.co += displacement
        
        # Flatten bottom slightly for ground contact
        bottom_verts = sorted(bm.verts, key=lambda v: v.co.z)[:len(bm.verts) // 4]
        min_z = min(v.co.z for v in bm.verts)
        for v in bottom_verts:
            if v.co.z < min_z + self.base_size * 0.2:
                v.co.z = min_z + self._random.uniform(0, self.base_size * 0.1)
        
        bm.to_mesh(obj.data)
        bm.free()
        
        # Normals are calculated automatically in Blender 4.1+
        obj.data.update()
    
    def _create_rock_cluster(self, position: tuple, num_rocks: int, 
                             cluster_radius: float) -> list:
        """
        Create a cluster of rocks.
        
        Args:
            position: Center position for cluster
            num_rocks: Number of rocks in cluster
            cluster_radius: Radius of cluster distribution
            
        Returns:
            List of rock objects
        """
        if not BPY_AVAILABLE:
            return []
        
        rocks = []
        for i in range(num_rocks):
            # Random position within cluster
            angle = self._random.uniform(0, 2 * math.pi)
            dist = self._random.uniform(0, cluster_radius)
            rock_pos = (
                position[0] + math.cos(angle) * dist,
                position[1] + math.sin(angle) * dist,
                position[2]
            )
            
            # Varied size
            size = self.base_size * self._random.uniform(0.3, 1.0)
            
            # Create rock
            rock = self._create_single_rock(rock_pos, size)
            if rock:
                rocks.append(rock)
        
        return rocks
    
    def _create_single_rock(self, position: tuple, size: float) -> 'bpy.types.Object':
        """
        Create a single rock at specified position.
        
        Args:
            position: World position
            size: Rock size
            
        Returns:
            Blender object
        """
        if not BPY_AVAILABLE:
            return None
        
        # Create icosphere base
        bpy.ops.mesh.primitive_ico_sphere_add(
            radius=size,
            subdivisions=self.detail_level,
            location=position
        )
        rock = bpy.context.active_object
        rock.name = f"{self.name}_{len(self.created_objects)}"
        
        # Apply random displacement
        self._apply_rock_displacement(rock, self.displacement_strength)
        
        # Random scale for variety
        scale_x = self._random.uniform(0.7, 1.3)
        scale_y = self._random.uniform(0.7, 1.3)
        scale_z = self._random.uniform(0.5, 1.0)  # Tend to be flatter
        rock.scale = (scale_x, scale_y, scale_z)
        
        # Random rotation
        rock.rotation_euler = (
            self._random.uniform(0, 0.3),
            self._random.uniform(0, 0.3),
            self._random.uniform(0, 2 * math.pi)
        )
        
        # Apply material
        rock_mat = self.material_gen.create_rock_material(self.rock_type)
        self.assign_material(rock, rock_mat)
        
        ProceduralUtils.smooth_shade(rock)
        
        return rock
    
    def generate(self, size: float = None, 
                 displacement: float = None) -> 'bpy.types.Object':
        """
        Generate a single procedural rock.
        
        Args:
            size: Override base size
            displacement: Override displacement strength
            
        Returns:
            Blender object
        """
        if not BPY_AVAILABLE:
            print("Cannot generate rock: bpy not available")
            return None
        
        ProceduralUtils.deselect_all()
        
        if size is not None:
            self.base_size = size
        if displacement is not None:
            self.displacement_strength = displacement
        
        rock = self._create_single_rock(self.position, self.base_size)
        
        if rock:
            self.created_objects.append(rock)
        
        return rock
    
    def generate_multiple(self, count: int, area_center: tuple = (0, 0, 0),
                         area_radius: float = 10.0,
                         cluster_probability: float = 0.3,
                         size_range: tuple = (0.2, 1.0)) -> list:
        """
        Generate multiple rocks with random variations.
        
        Args:
            count: Number of rocks/clusters to generate
            area_center: Center of distribution area
            area_radius: Radius of distribution area
            cluster_probability: Chance of creating rock cluster
            size_range: (min, max) size multiplier range
            
        Returns:
            List of generated rock objects
        """
        if not BPY_AVAILABLE:
            return []
        
        rocks = []
        rock_types = ['granite', 'moss_covered', 'dark']
        
        for i in range(count):
            # Random position
            pos = self.random_position_in_area(area_center, area_radius)
            
            # Random rock type
            self.rock_type = self.random_choice(rock_types)
            
            # Random size
            self.base_size = self._random.uniform(size_range[0], size_range[1])
            
            # Decide if cluster or single rock
            if self._random.random() < cluster_probability:
                cluster_rocks = self._create_rock_cluster(
                    pos, 
                    self.random_int(3, 6),
                    self.base_size * 1.5
                )
                for rock in cluster_rocks:
                    if rock:
                        self.created_objects.append(rock)
                        self.add_to_collection(rock, "Rocks")
                        rocks.append(rock)
            else:
                rock = self._create_single_rock(pos, self.base_size)
                if rock:
                    self.created_objects.append(rock)
                    self.add_to_collection(rock, "Rocks")
                    rocks.append(rock)
        
        return rocks


class CrystalGenerator(BaseProceduralObject):
    """
    Procedural crystal generator for magical forest elements.
    
    Creates glowing crystals with faceted surfaces.
    """
    
    def __init__(self, seed: int = None, color: tuple = (0.5, 0.8, 1.0, 1.0)):
        """
        Initialize crystal generator.
        
        Args:
            seed: Random seed
            color: RGBA crystal color
        """
        super().__init__(name="Crystal", seed=seed)
        self.color = color
        self.material_gen = MaterialGenerator(seed=seed)
    
    def generate(self, height: float = 1.0, 
                 radius: float = 0.2) -> 'bpy.types.Object':
        """
        Generate a single crystal.
        
        Args:
            height: Crystal height
            radius: Base radius
            
        Returns:
            Blender object
        """
        if not BPY_AVAILABLE:
            return None
        
        ProceduralUtils.deselect_all()
        
        # Create elongated cone for crystal
        bpy.ops.mesh.primitive_cone_add(
            radius1=radius,
            radius2=radius * 0.1,
            depth=height,
            vertices=6,  # Hexagonal for crystal look
            location=self.position
        )
        crystal = bpy.context.active_object
        crystal.name = f"{self.name}_{len(self.created_objects)}"
        
        # Random rotation tilt
        crystal.rotation_euler = (
            self._random.uniform(-0.3, 0.3),
            self._random.uniform(-0.3, 0.3),
            self._random.uniform(0, 2 * math.pi)
        )
        
        # Apply crystal material
        crystal_mat = self.material_gen.create_crystal_material(self.color)
        self.assign_material(crystal, crystal_mat)
        
        self.created_objects.append(crystal)
        return crystal
    
    def generate_multiple(self, count: int, area_center: tuple = (0, 0, 0),
                         area_radius: float = 5.0,
                         height_range: tuple = (0.5, 2.0)) -> list:
        """
        Generate multiple crystals.
        
        Args:
            count: Number of crystals
            area_center: Center of distribution
            area_radius: Distribution radius
            height_range: (min, max) height range
            
        Returns:
            List of crystal objects
        """
        if not BPY_AVAILABLE:
            return []
        
        crystals = []
        colors = [
            (0.5, 0.8, 1.0, 1.0),  # Blue
            (0.8, 0.5, 1.0, 1.0),  # Purple
            (0.5, 1.0, 0.8, 1.0),  # Cyan/green
            (1.0, 0.8, 0.5, 1.0),  # Orange/amber
        ]
        
        for i in range(count):
            pos = self.random_position_in_area(area_center, area_radius)
            self.position = pos
            
            self.color = self.random_choice(colors)
            height = self._random.uniform(height_range[0], height_range[1])
            radius = height * self._random.uniform(0.1, 0.25)
            
            crystal = self.generate(height=height, radius=radius)
            if crystal:
                self.add_to_collection(crystal, "Crystals")
                crystals.append(crystal)
        
        return crystals
