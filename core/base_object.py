"""
base_object.py - Abstract base class for all procedural objects

This module defines the base class that all procedural generators inherit from.
It provides common functionality for object creation, transformation, and management.
"""

from abc import ABC, abstractmethod
import random
import math

# Try to import bpy - will only work inside Blender
try:
    import bpy
    import bmesh
    from mathutils import Vector, Euler
    BPY_AVAILABLE = True
except ImportError:
    BPY_AVAILABLE = False
    print("Warning: bpy not available. Running outside of Blender.")


class BaseProceduralObject(ABC):
    """
    Abstract base class for procedural object generation.
    
    All procedural generators (trees, rocks, mushrooms, etc.) inherit from this class.
    Provides common functionality for:
    - Random seed management for reproducibility
    - Position, rotation, and scale transformations
    - Object naming and collection management
    - Material assignment
    
    Attributes:
        name (str): Base name for generated objects
        seed (int): Random seed for reproducible generation
        position (tuple): XYZ position in world space
        rotation (tuple): XYZ rotation in radians
        scale (tuple): XYZ scale factors
        created_objects (list): List of Blender objects created by this generator
    """
    
    def __init__(self, name: str = "ProceduralObject", seed: int | None = None):
        """
        Initialize the procedural object generator.
        
        Args:
            name: Base name prefix for generated objects
            seed: Random seed for reproducibility (None for random seed)
        """
        self.name = name
        self.seed = seed if seed is not None else random.randint(0, 999999)
        self.position = (0, 0, 0)
        self.rotation = (0, 0, 0)
        self.scale = (1, 1, 1)
        self.created_objects = []
        self._random = random.Random(self.seed)
        
    def set_seed(self, seed: int) -> None:
        """
        Set a new random seed for generation.
        
        Args:
            seed: New random seed value
        """
        self.seed = seed
        self._random = random.Random(seed)
        
    def get_random(self) -> random.Random:
        """
        Get the random number generator instance.
        
        Returns:
            Random instance seeded with this object's seed
        """
        return self._random
    
    def random_float(self, min_val: float, max_val: float) -> float:
        """
        Generate a random float within a range.
        
        Args:
            min_val: Minimum value (inclusive)
            max_val: Maximum value (inclusive)
            
        Returns:
            Random float between min_val and max_val
        """
        return self._random.uniform(min_val, max_val)
    
    def random_int(self, min_val: int, max_val: int) -> int:
        """
        Generate a random integer within a range.
        
        Args:
            min_val: Minimum value (inclusive)
            max_val: Maximum value (inclusive)
            
        Returns:
            Random integer between min_val and max_val
        """
        return self._random.randint(min_val, max_val)
    
    def random_choice(self, options: list):
        """
        Choose a random element from a list.
        
        Args:
            options: List of options to choose from
            
        Returns:
            Randomly selected element from options
        """
        return self._random.choice(options)
    
    def random_position_in_area(self, center: tuple, radius: float, 
                                 height_range: tuple = (0, 0)) -> tuple:
        """
        Generate a random position within a circular area.
        
        Args:
            center: Center point (x, y, z)
            radius: Maximum distance from center
            height_range: (min_z, max_z) height variation
            
        Returns:
            Random (x, y, z) position tuple
        """
        angle = self._random.uniform(0, 2 * math.pi)
        dist = self._random.uniform(0, radius)
        x = center[0] + math.cos(angle) * dist
        y = center[1] + math.sin(angle) * dist
        z = center[2] + self._random.uniform(height_range[0], height_range[1])
        return (x, y, z)
    
    def set_transform(self, position: tuple | None = None, rotation: tuple | None = None, 
                      scale: tuple | None = None) -> 'BaseProceduralObject':
        """
        Set the transformation for generated objects.
        
        Args:
            position: (x, y, z) position tuple
            rotation: (rx, ry, rz) rotation in radians
            scale: (sx, sy, sz) scale factors
            
        Returns:
            Self for method chaining
        """
        if position is not None:
            self.position = position
        if rotation is not None:
            self.rotation = rotation
        if scale is not None:
            self.scale = scale
        return self
    
    def apply_transform(self, obj) -> None:
        """
        Apply stored transformation to a Blender object.
        
        Args:
            obj: Blender object to transform
        """
        if not BPY_AVAILABLE:
            return
            
        obj.location = Vector(self.position)
        obj.rotation_euler = Euler(self.rotation)
        obj.scale = Vector(self.scale)
    
    def add_to_collection(self, obj, collection_name: str) -> None:
        """
        Add an object to a specified collection.
        
        Creates the collection if it doesn't exist.
        
        Args:
            obj: Blender object to add
            collection_name: Name of collection to add to
        """
        if not BPY_AVAILABLE:
            return
            
        # Get or create the collection
        if collection_name not in bpy.data.collections:
            collection = bpy.data.collections.new(collection_name)
            bpy.context.scene.collection.children.link(collection)
        else:
            collection = bpy.data.collections[collection_name]
        
        # Link object to collection
        if obj.name not in collection.objects:
            collection.objects.link(obj)
        
        # Unlink from scene collection if present
        if obj.name in bpy.context.scene.collection.objects:
            bpy.context.scene.collection.objects.unlink(obj)
    
    def assign_material(self, obj, material) -> None:
        """
        Assign a material to an object.
        
        Args:
            obj: Blender object
            material: Blender material to assign
        """
        if not BPY_AVAILABLE or material is None:
            return
            
        if obj.data.materials:
            obj.data.materials[0] = material
        else:
            obj.data.materials.append(material)
    
    def cleanup(self) -> None:
        """
        Remove all objects created by this generator.
        """
        if not BPY_AVAILABLE:
            return
            
        for obj in self.created_objects:
            if obj and obj.name in bpy.data.objects:
                bpy.data.objects.remove(obj, do_unlink=True)
        self.created_objects.clear()
    
    @abstractmethod
    def generate(self, **kwargs):
        """
        Generate the procedural object(s).
        
        Must be implemented by subclasses.
        
        Args:
            **kwargs: Generator-specific parameters
            
        Returns:
            Generated Blender object(s)
        """
        pass
    
    @abstractmethod
    def generate_multiple(self, count: int, area_center: tuple, 
                         area_radius: float, **kwargs) -> list:
        """
        Generate multiple instances with random variations.
        
        Must be implemented by subclasses.
        
        Args:
            count: Number of objects to generate
            area_center: Center point for distribution
            area_radius: Radius of distribution area
            **kwargs: Generator-specific parameters
            
        Returns:
            List of generated Blender objects
        """
        pass
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name='{self.name}', seed={self.seed})"


class ProceduralUtils:
    """
    Utility class with static methods for procedural generation.
    
    Contains helper functions for common mesh operations, noise generation,
    and mathematical utilities used across different generators.
    """
    
    @staticmethod
    def check_bpy_available() -> bool:
        """
        Check if bpy module is available.
        
        Returns:
            True if running inside Blender, False otherwise
        """
        return BPY_AVAILABLE
    
    @staticmethod
    def deselect_all() -> None:
        """Deselect all objects in the scene."""
        if BPY_AVAILABLE:
            bpy.ops.object.select_all(action='DESELECT')
    
    @staticmethod
    def select_object(obj) -> None:
        """
        Select and make an object active.
        
        Args:
            obj: Blender object to select
        """
        if BPY_AVAILABLE and obj:
            bpy.context.view_layer.objects.active = obj
            obj.select_set(True)
    
    @staticmethod
    def apply_subdivision(obj, levels: int = 1) -> None:
        """
        Apply subdivision surface modifier to an object.
        
        Args:
            obj: Blender object
            levels: Subdivision levels
        """
        if not BPY_AVAILABLE:
            return
            
        modifier = obj.modifiers.new(name="Subdivision", type='SUBSURF')
        modifier.levels = levels
        modifier.render_levels = levels + 1
    
    @staticmethod
    def apply_displacement(obj, strength: float = 0.1, 
                          texture_type: str = 'CLOUDS') -> None:
        """
        Apply displacement modifier with procedural texture.
        
        Args:
            obj: Blender object
            strength: Displacement strength
            texture_type: Type of procedural texture
        """
        if not BPY_AVAILABLE:
            return
            
        # Create texture
        tex = bpy.data.textures.new(f"{obj.name}_disp_tex", type=texture_type)
        
        # Add displacement modifier
        modifier = obj.modifiers.new(name="Displacement", type='DISPLACE')
        modifier.texture = tex
        modifier.strength = strength
    
    @staticmethod
    def smooth_shade(obj) -> None:
        """
        Apply smooth shading to an object.
        
        Args:
            obj: Blender object
        """
        if not BPY_AVAILABLE:
            return
            
        for polygon in obj.data.polygons:
            polygon.use_smooth = True
    
    @staticmethod
    def noise_3d(x: float, y: float, z: float, scale: float = 1.0) -> float:
        """
        Simple 3D noise function based on sine waves.
        
        Args:
            x, y, z: Input coordinates
            scale: Noise scale factor
            
        Returns:
            Noise value between -1 and 1
        """
        return (math.sin(x * scale) * math.cos(y * scale) + 
                math.sin(y * scale) * math.cos(z * scale) +
                math.sin(z * scale) * math.cos(x * scale)) / 3.0
    
    @staticmethod  
    def lerp(a: float, b: float, t: float) -> float:
        """
        Linear interpolation between two values.
        
        Args:
            a: Start value
            b: End value
            t: Interpolation factor (0-1)
            
        Returns:
            Interpolated value
        """
        return a + (b - a) * t
    
    @staticmethod
    def clamp(value: float, min_val: float, max_val: float) -> float:
        """
        Clamp a value between min and max.
        
        Args:
            value: Value to clamp
            min_val: Minimum value
            max_val: Maximum value
            
        Returns:
            Clamped value
        """
        return max(min_val, min(max_val, value))
    
    @staticmethod
    def map_range(value: float, in_min: float, in_max: float, 
                  out_min: float, out_max: float) -> float:
        """
        Map a value from one range to another.
        
        Args:
            value: Input value
            in_min, in_max: Input range
            out_min, out_max: Output range
            
        Returns:
            Mapped value in output range
        """
        return (value - in_min) * (out_max - out_min) / (in_max - in_min) + out_min
