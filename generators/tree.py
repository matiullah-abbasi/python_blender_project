"""
tree.py - Procedural Tree Generator

This module creates procedurally generated trees with randomized
trunk shapes, branches, and foliage clusters.
"""

import math
import random

try:
    import bpy
    import bmesh
    from mathutils import Vector, Matrix, Euler
    BPY_AVAILABLE = True
except ImportError:
    BPY_AVAILABLE = False

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.base_object import BaseProceduralObject, ProceduralUtils
from core.materials import MaterialGenerator


class TreeGenerator(BaseProceduralObject):
    """
    Procedural tree generator using recursive branching.
    
    Creates stylized low-poly trees with:
    - Tapered trunk with random variation
    - Recursive branching structure
    - Foliage clusters (cone or icosphere based)
    
    Attributes:
        trunk_height (float): Base height of the trunk
        trunk_radius (float): Base radius of the trunk
        branch_levels (int): Number of branching iterations
        foliage_density (float): Density of leaf clusters
        style (str): Tree style ('pine', 'oak', 'willow')
    """
    
    def __init__(self, seed: int = None, style: str = 'oak'):
        """
        Initialize the tree generator.
        
        Args:
            seed: Random seed for reproducible trees
            style: Tree style ('pine', 'oak', 'willow')
        """
        super().__init__(name="Tree", seed=seed)
        self.style = style
        self.material_gen = MaterialGenerator(seed=seed)
        
        # Default parameters based on style
        self._set_style_parameters()
    
    def _set_style_parameters(self) -> None:
        """Set tree parameters based on style."""
        if self.style == 'pine':
            self.trunk_height = 3.0
            self.trunk_radius = 0.15
            self.branch_levels = 1
            self.foliage_style = 'cone'
            self.foliage_layers = 4
        elif self.style == 'willow':
            self.trunk_height = 2.5
            self.trunk_radius = 0.2
            self.branch_levels = 2
            self.foliage_style = 'drooping'
            self.foliage_layers = 3
        else:  # oak
            self.trunk_height = 2.0
            self.trunk_radius = 0.25
            self.branch_levels = 2
            self.foliage_style = 'cluster'
            self.foliage_layers = 3
    
    def _create_trunk(self, height: float, base_radius: float, 
                      segments: int = 8) -> 'bpy.types.Object':
        """
        Create a tapered tree trunk with random variation.
        
        Args:
            height: Trunk height
            base_radius: Radius at the base
            segments: Number of circumference segments
            
        Returns:
            Blender object representing the trunk
        """
        if not BPY_AVAILABLE:
            return None
        
        # Create cylinder as base
        bpy.ops.mesh.primitive_cylinder_add(
            radius=base_radius,
            depth=height,
            vertices=segments,
            location=(0, 0, height / 2)
        )
        trunk = bpy.context.active_object
        trunk.name = f"{self.name}_Trunk"
        
        # Add taper using mesh editing
        bm = bmesh.new()
        bm.from_mesh(trunk.data)
        
        # Scale top vertices to create taper
        top_verts = [v for v in bm.verts if v.co.z > height * 0.4]
        for v in top_verts:
            factor = 1 - (v.co.z / height) * 0.6
            # Add random variation
            variation = 1 + self._random.uniform(-0.1, 0.1)
            v.co.x *= factor * variation
            v.co.y *= factor * variation
        
        # Add slight bend/twist
        bend_factor = self._random.uniform(-0.1, 0.1)
        for v in bm.verts:
            height_factor = v.co.z / height
            v.co.x += bend_factor * height_factor * height_factor
            v.co.y += bend_factor * 0.5 * height_factor * height_factor
        
        bm.to_mesh(trunk.data)
        bm.free()
        
        # Apply bark material
        bark_mat = self.material_gen.create_bark_material()
        self.assign_material(trunk, bark_mat)
        
        ProceduralUtils.smooth_shade(trunk)
        
        return trunk
    
    def _create_branch(self, start_pos: tuple, direction: tuple, 
                       length: float, radius: float) -> 'bpy.types.Object':
        """
        Create a single branch.
        
        Args:
            start_pos: Starting position (x, y, z)
            direction: Direction vector (dx, dy, dz)
            length: Branch length
            radius: Branch radius
            
        Returns:
            Blender object representing the branch
        """
        if not BPY_AVAILABLE:
            return None
        
        # Normalize direction
        dir_vec = Vector(direction).normalized()
        
        # Calculate end position
        end_pos = Vector(start_pos) + dir_vec * length
        
        # Create cylinder
        bpy.ops.mesh.primitive_cylinder_add(
            radius=radius,
            depth=length,
            vertices=6,
            location=((start_pos[0] + end_pos[0]) / 2,
                     (start_pos[1] + end_pos[1]) / 2,
                     (start_pos[2] + end_pos[2]) / 2)
        )
        branch = bpy.context.active_object
        branch.name = f"{self.name}_Branch"
        
        # Rotate to match direction
        up = Vector((0, 0, 1))
        rot_axis = up.cross(dir_vec)
        if rot_axis.length > 0.001:
            rot_axis.normalize()
            angle = math.acos(max(-1, min(1, up.dot(dir_vec))))
            rot_matrix = Matrix.Rotation(angle, 4, rot_axis)
            branch.rotation_euler = rot_matrix.to_euler()
        
        # Apply bark material
        bark_mat = self.material_gen.create_bark_material()
        self.assign_material(branch, bark_mat)
        
        return branch
    
    def _create_pine_foliage(self, position: tuple, size: float) -> list:
        """
        Create pine tree foliage (stacked cones).
        
        Args:
            position: Base position for foliage
            size: Overall size multiplier
            
        Returns:
            List of foliage objects
        """
        if not BPY_AVAILABLE:
            return []
        
        foliage_objects = []
        
        for i in range(self.foliage_layers):
            layer_height = position[2] + i * size * 0.4
            layer_radius = size * (1 - i * 0.15)
            cone_height = size * 0.6
            
            bpy.ops.mesh.primitive_cone_add(
                radius1=layer_radius,
                radius2=0.05,
                depth=cone_height,
                vertices=8,
                location=(position[0], position[1], layer_height + cone_height / 2)
            )
            cone = bpy.context.active_object
            cone.name = f"{self.name}_Foliage_{i}"
            
            # Apply leaf material with variation
            leaf_mat = self.material_gen.create_leaf_material(
                hue_variation=0.1 + i * 0.02
            )
            self.assign_material(cone, leaf_mat)
            
            ProceduralUtils.smooth_shade(cone)
            foliage_objects.append(cone)
        
        return foliage_objects
    
    def _create_cluster_foliage(self, position: tuple, size: float) -> list:
        """
        Create clustered foliage (icospheres).
        
        Args:
            position: Center position for foliage
            size: Overall size multiplier
            
        Returns:
            List of foliage objects
        """
        if not BPY_AVAILABLE:
            return []
        
        foliage_objects = []
        num_clusters = self.random_int(4, 8)
        
        for i in range(num_clusters):
            # Random position around the center
            angle = self._random.uniform(0, 2 * math.pi)
            dist = self._random.uniform(0, size * 0.6)
            height_offset = self._random.uniform(-size * 0.3, size * 0.4)
            
            cluster_pos = (
                position[0] + math.cos(angle) * dist,
                position[1] + math.sin(angle) * dist,
                position[2] + height_offset
            )
            cluster_size = size * self._random.uniform(0.4, 0.8)
            
            bpy.ops.mesh.primitive_ico_sphere_add(
                radius=cluster_size,
                subdivisions=2,
                location=cluster_pos
            )
            cluster = bpy.context.active_object
            cluster.name = f"{self.name}_FoliageCluster_{i}"
            
            # Squash vertically for more natural look
            cluster.scale.z = self._random.uniform(0.6, 0.9)
            
            # Apply leaf material
            leaf_mat = self.material_gen.create_leaf_material(
                hue_variation=self._random.uniform(0.05, 0.15)
            )
            self.assign_material(cluster, leaf_mat)
            
            ProceduralUtils.smooth_shade(cluster)
            foliage_objects.append(cluster)
        
        return foliage_objects
    
    def _create_drooping_foliage(self, position: tuple, size: float) -> list:
        """
        Create willow-style drooping foliage.
        
        Args:
            position: Center position for foliage
            size: Overall size multiplier
            
        Returns:
            List of foliage objects
        """
        if not BPY_AVAILABLE:
            return []
        
        foliage_objects = []
        num_branches = self.random_int(12, 20)
        
        for i in range(num_branches):
            angle = (i / num_branches) * 2 * math.pi + self._random.uniform(-0.2, 0.2)
            
            # Create drooping curve using multiple small spheres
            for j in range(5):
                droop = j * 0.4
                outward = j * 0.3
                
                sphere_pos = (
                    position[0] + math.cos(angle) * (size * 0.3 + outward),
                    position[1] + math.sin(angle) * (size * 0.3 + outward),
                    position[2] - droop
                )
                sphere_size = size * 0.15 * (1 - j * 0.15)
                
                bpy.ops.mesh.primitive_ico_sphere_add(
                    radius=sphere_size,
                    subdivisions=1,
                    location=sphere_pos
                )
                sphere = bpy.context.active_object
                sphere.name = f"{self.name}_Droop_{i}_{j}"
                
                leaf_mat = self.material_gen.create_leaf_material()
                self.assign_material(sphere, leaf_mat)
                
                foliage_objects.append(sphere)
        
        return foliage_objects
    
    def generate(self, height_variation: float = 0.3, 
                 radius_variation: float = 0.2) -> 'bpy.types.Object':
        """
        Generate a single procedural tree.
        
        Args:
            height_variation: Random variation in height (0-1)
            radius_variation: Random variation in radius (0-1)
            
        Returns:
            Parent empty object containing the tree
        """
        if not BPY_AVAILABLE:
            print("Cannot generate tree: bpy not available")
            return None
        
        ProceduralUtils.deselect_all()
        
        # Calculate varied parameters
        height = self.trunk_height * (1 + self._random.uniform(-height_variation, height_variation))
        radius = self.trunk_radius * (1 + self._random.uniform(-radius_variation, radius_variation))
        
        # Create parent empty for the tree
        bpy.ops.object.empty_add(type='PLAIN_AXES', location=self.position)
        tree_parent = bpy.context.active_object
        tree_parent.name = f"{self.name}_{self.seed}"
        
        # Create trunk
        trunk = self._create_trunk(height, radius)
        if trunk:
            trunk.parent = tree_parent
            self.created_objects.append(trunk)
        
        # Create foliage based on style
        foliage_pos = (0, 0, height * 0.7)
        foliage_size = height * 0.5
        
        if self.foliage_style == 'cone':
            foliage_objects = self._create_pine_foliage(foliage_pos, foliage_size)
        elif self.foliage_style == 'drooping':
            foliage_objects = self._create_drooping_foliage(foliage_pos, foliage_size)
        else:  # cluster
            foliage_objects = self._create_cluster_foliage(foliage_pos, foliage_size)
        
        # Parent foliage to tree
        for obj in foliage_objects:
            obj.parent = tree_parent
            self.created_objects.append(obj)
        
        # Apply overall transform
        self.apply_transform(tree_parent)
        self.created_objects.append(tree_parent)
        
        return tree_parent
    
    def generate_multiple(self, count: int, area_center: tuple = (0, 0, 0),
                         area_radius: float = 10.0, 
                         min_spacing: float = 1.5,
                         style_weights: dict = None) -> list:
        """
        Generate multiple trees with random variations.
        
        Args:
            count: Number of trees to generate
            area_center: Center of distribution area
            area_radius: Radius of distribution area
            min_spacing: Minimum distance between trees
            style_weights: Dict of style -> probability weight
            
        Returns:
            List of generated tree parent objects
        """
        if not BPY_AVAILABLE:
            return []
        
        trees = []
        positions = []
        styles = ['pine', 'oak', 'willow']
        
        if style_weights is None:
            style_weights = {'pine': 0.4, 'oak': 0.4, 'willow': 0.2}
        
        attempts = 0
        max_attempts = count * 10
        
        while len(trees) < count and attempts < max_attempts:
            attempts += 1
            
            # Generate random position
            pos = self.random_position_in_area(area_center, area_radius)
            
            # Check minimum spacing
            too_close = False
            for existing_pos in positions:
                dist = math.sqrt(
                    (pos[0] - existing_pos[0])**2 + 
                    (pos[1] - existing_pos[1])**2
                )
                if dist < min_spacing:
                    too_close = True
                    break
            
            if too_close:
                continue
            
            # Select style based on weights
            rand_val = self._random.random()
            cumulative = 0
            selected_style = 'oak'
            for style, weight in style_weights.items():
                cumulative += weight
                if rand_val <= cumulative:
                    selected_style = style
                    break
            
            # Create tree with new seed for variation
            tree_seed = self.seed + len(trees)
            self.set_seed(tree_seed)
            self.style = selected_style
            self._set_style_parameters()
            
            # Random rotation
            rotation = (0, 0, self._random.uniform(0, 2 * math.pi))
            
            # Random scale variation
            scale_factor = self._random.uniform(0.7, 1.3)
            scale = (scale_factor, scale_factor, scale_factor)
            
            self.set_transform(position=pos, rotation=rotation, scale=scale)
            
            tree = self.generate()
            if tree:
                trees.append(tree)
                positions.append(pos)
                
                # Add to collection
                self.add_to_collection(tree, "Trees")
        
        return trees
