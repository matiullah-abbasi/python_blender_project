"""
scene_manager.py - Scene Management Module

This module orchestrates the entire scene generation process,
coordinating all generators and managing scene setup.
"""

import random
import json
import os

try:
    import bpy
    from mathutils import Vector
    BPY_AVAILABLE = True
except ImportError:
    BPY_AVAILABLE = False

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.materials import MaterialGenerator
from core.animation import AnimationController
from generators.tree import TreeGenerator
from generators.rock import RockGenerator, CrystalGenerator
from generators.mushroom import MushroomGenerator
from generators.firefly import FireflyGenerator, FireflySwarm
from generators.grass import GrassGenerator
from generators.ground import GroundGenerator


class SceneConfig:
    """
    Configuration class for scene generation parameters.
    
    Holds all configurable parameters for the procedural scene.
    Can be loaded from/saved to JSON files.
    """
    
    def __init__(self):
        """Initialize with default configuration."""
        # Global settings
        self.seed = random.randint(0, 999999)
        self.scene_radius = 12.0
        
        # Object counts
        self.tree_count = 8
        self.rock_count = 10
        self.mushroom_count = 15
        self.firefly_count = 20
        self.grass_patch_count = 25
        self.crystal_count = 5
        
        # Tree settings
        self.tree_min_spacing = 2.0
        self.tree_style_weights = {'pine': 0.3, 'oak': 0.5, 'willow': 0.2}
        
        # Animation settings
        self.animation_enabled = True
        self.animation_frames = 250
        self.animation_fps = 24
        self.wind_strength = 0.15
        
        # Environment settings
        self.ground_size = 30.0
        self.ground_subdivisions = 50
        
        # Lighting settings
        self.use_hdri = False
        self.ambient_color = (0.1, 0.15, 0.2)
        self.sun_strength = 2.0
        
    def to_dict(self) -> dict:
        """Convert configuration to dictionary."""
        return {
            'seed': self.seed,
            'scene_radius': self.scene_radius,
            'tree_count': self.tree_count,
            'rock_count': self.rock_count,
            'mushroom_count': self.mushroom_count,
            'firefly_count': self.firefly_count,
            'grass_patch_count': self.grass_patch_count,
            'crystal_count': self.crystal_count,
            'tree_min_spacing': self.tree_min_spacing,
            'tree_style_weights': self.tree_style_weights,
            'animation_enabled': self.animation_enabled,
            'animation_frames': self.animation_frames,
            'animation_fps': self.animation_fps,
            'wind_strength': self.wind_strength,
            'ground_size': self.ground_size,
            'ground_subdivisions': self.ground_subdivisions,
            'ambient_color': list(self.ambient_color),
            'sun_strength': self.sun_strength
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'SceneConfig':
        """Create configuration from dictionary."""
        config = cls()
        for key, value in data.items():
            if hasattr(config, key):
                if key == 'ambient_color':
                    value = tuple(value)
                setattr(config, key, value)
        return config
    
    def save_to_file(self, filepath: str) -> None:
        """Save configuration to JSON file."""
        with open(filepath, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)
    
    @classmethod
    def load_from_file(cls, filepath: str) -> 'SceneConfig':
        """Load configuration from JSON file."""
        with open(filepath, 'r') as f:
            data = json.load(f)
        return cls.from_dict(data)


class SceneManager:
    """
    Main scene manager that orchestrates all procedural generation.
    
    Responsible for:
    - Scene initialization and cleanup
    - Coordinating all object generators
    - Setting up lighting and environment
    - Managing collections and organization
    - Triggering animations
    
    Attributes:
        config (SceneConfig): Scene configuration
        generators (dict): Dictionary of active generators
        created_objects (list): All objects created in the scene
    """
    
    def __init__(self, config: SceneConfig | None = None):
        """
        Initialize scene manager.
        
        Args:
            config: Scene configuration (creates default if None)
        """
        self.config = config if config is not None else SceneConfig()
        self._random = random.Random(self.config.seed)
        
        # Initialize generators
        self.generators = {}
        self.created_objects = []
        
        # Animation controller
        self.animation_controller = None
        
        # Track generated elements
        self.trees = []
        self.rocks = []
        self.mushrooms = []
        self.fireflies = []
        self.grass_patches = []
        self.crystals = []
        self.ground = None
    
    def _check_bpy(self) -> bool:
        """Check if bpy is available."""
        if not BPY_AVAILABLE:
            print("Error: bpy module not available. Run this script inside Blender.")
            return False
        return True
    
    def clear_scene(self) -> None:
        """
        Clear all objects from the current scene.
        
        Removes all mesh objects, empties, and unused data.
        """
        if not self._check_bpy():
            return
        
        print("Clearing scene...")
        
        # Deselect all
        bpy.ops.object.select_all(action='DESELECT')
        
        # Select all mesh objects and empties
        for obj in bpy.data.objects:
            if obj.type in ['MESH', 'EMPTY', 'LIGHT', 'CAMERA']:
                obj.select_set(True)
        
        # Delete selected objects
        bpy.ops.object.delete()
        
        # Clean up orphaned data
        for mesh in bpy.data.meshes:
            if mesh.users == 0:
                bpy.data.meshes.remove(mesh)
        
        for material in bpy.data.materials:
            if material.users == 0:
                bpy.data.materials.remove(material)
        
        # Remove custom collections (keep Scene Collection)
        for collection in bpy.data.collections:
            bpy.data.collections.remove(collection)
        
        print("Scene cleared.")
    
    def setup_collections(self) -> None:
        """Create organized collections for scene objects."""
        if not self._check_bpy():
            return
        
        collection_names = [
            "Environment",
            "Trees", 
            "Rocks",
            "Crystals",
            "Mushrooms",
            "Fireflies",
            "Grass",
            "Lighting"
        ]
        
        for name in collection_names:
            if name not in bpy.data.collections:
                collection = bpy.data.collections.new(name)
                bpy.context.scene.collection.children.link(collection)
    
    def setup_lighting(self) -> None:
        """
        Set up scene lighting for forest atmosphere.
        
        Creates ambient world lighting and key lights.
        """
        if not self._check_bpy():
            return
        
        print("Setting up lighting...")
        
        # Set world background
        world = bpy.context.scene.world
        if world is None:
            world = bpy.data.worlds.new("ForestWorld")
            bpy.context.scene.world = world
        
        world.use_nodes = True
        nodes = world.node_tree.nodes
        links = world.node_tree.links
        
        # Clear existing nodes
        nodes.clear()
        
        # Create background node
        output = nodes.new('ShaderNodeOutputWorld')
        output.location = (400, 0)
        
        background = nodes.new('ShaderNodeBackground')
        background.location = (100, 0)
        background.inputs['Color'].default_value = (*self.config.ambient_color, 1.0)
        background.inputs['Strength'].default_value = 0.5
        
        links.new(background.outputs['Background'], output.inputs['Surface'])
        
        # Get scene collection for linking objects
        scene_collection = bpy.context.scene.collection
        
        # Add sun lamp for key light
        sun_data = bpy.data.lights.new(name="Sun", type='SUN')
        sun_data.energy = self.config.sun_strength
        sun_data.color = (1.0, 0.95, 0.8)
        
        sun_object = bpy.data.objects.new("Sun", sun_data)
        scene_collection.objects.link(sun_object)
        sun_object.rotation_euler = (0.8, 0.2, 0.5)
        
        # Add fill light
        fill_data = bpy.data.lights.new(name="FillLight", type='AREA')
        fill_data.energy = 50
        fill_data.color = (0.6, 0.8, 1.0)
        fill_data.size = 10
        
        fill_object = bpy.data.objects.new("FillLight", fill_data)
        scene_collection.objects.link(fill_object)
        fill_object.location = (-5, 5, 8)
        fill_object.rotation_euler = (0.5, -0.3, 0)
        
        # Move lights to Lighting collection
        if "Lighting" in bpy.data.collections:
            lighting_col = bpy.data.collections["Lighting"]
            
            for obj in [sun_object, fill_object]:
                if obj.name in scene_collection.objects:
                    scene_collection.objects.unlink(obj)
                if obj.name not in lighting_col.objects:
                    lighting_col.objects.link(obj)
        
        print("Lighting setup complete.")
    
    def generate_ground(self) -> None:
        """Generate the ground plane with terrain."""
        if not self._check_bpy():
            return
        
        print("Generating ground...")
        
        ground_gen = GroundGenerator(seed=self.config.seed)
        ground_gen.size = self.config.ground_size
        ground_gen.subdivisions = self.config.ground_subdivisions
        
        self.ground = ground_gen.generate()
        self.generators['ground'] = ground_gen
        
        print("Ground generated.")
    
    def generate_trees(self) -> None:
        """Generate procedural trees."""
        if not self._check_bpy():
            return
        
        print(f"Generating {self.config.tree_count} trees...")
        
        tree_gen = TreeGenerator(seed=self.config.seed)
        
        self.trees = tree_gen.generate_multiple(
            count=self.config.tree_count,
            area_center=(0, 0, 0),
            area_radius=self.config.scene_radius,
            min_spacing=self.config.tree_min_spacing,
            style_weights=self.config.tree_style_weights
        )
        
        self.generators['trees'] = tree_gen
        print(f"Generated {len(self.trees)} trees.")
    
    def generate_rocks(self) -> None:
        """Generate procedural rocks."""
        if not self._check_bpy():
            return
        
        print(f"Generating {self.config.rock_count} rocks...")
        
        rock_gen = RockGenerator(seed=self.config.seed + 100)
        
        self.rocks = rock_gen.generate_multiple(
            count=self.config.rock_count,
            area_center=(0, 0, 0),
            area_radius=self.config.scene_radius,
            cluster_probability=0.3,
            size_range=(0.2, 0.8)
        )
        
        self.generators['rocks'] = rock_gen
        print(f"Generated {len(self.rocks)} rocks.")
    
    def generate_crystals(self) -> None:
        """Generate magical crystals."""
        if not self._check_bpy():
            return
        
        print(f"Generating {self.config.crystal_count} crystals...")
        
        crystal_gen = CrystalGenerator(seed=self.config.seed + 200)
        
        self.crystals = crystal_gen.generate_multiple(
            count=self.config.crystal_count,
            area_center=(0, 0, 0),
            area_radius=self.config.scene_radius * 0.6,
            height_range=(0.5, 1.5)
        )
        
        self.generators['crystals'] = crystal_gen
        print(f"Generated {len(self.crystals)} crystals.")
    
    def generate_mushrooms(self) -> None:
        """Generate procedural mushrooms."""
        if not self._check_bpy():
            return
        
        print(f"Generating {self.config.mushroom_count} mushrooms...")
        
        mushroom_gen = MushroomGenerator(seed=self.config.seed + 300)
        
        self.mushrooms = mushroom_gen.generate_multiple(
            count=self.config.mushroom_count,
            area_center=(0, 0, 0),
            area_radius=self.config.scene_radius,
            cluster_probability=0.4
        )
        
        self.generators['mushrooms'] = mushroom_gen
        print(f"Generated {len(self.mushrooms)} mushrooms.")
    
    def generate_fireflies(self) -> None:
        """Generate animated fireflies."""
        if not self._check_bpy():
            return
        
        print(f"Generating {self.config.firefly_count} fireflies...")
        
        swarm = FireflySwarm(seed=self.config.seed + 400)
        
        self.fireflies = swarm.create_swarm(
            count=self.config.firefly_count,
            center=(0, 0, 2),
            spread=self.config.scene_radius * 0.8,
            animate=self.config.animation_enabled
        )
        
        self.generators['fireflies'] = swarm
        print(f"Generated {len(self.fireflies)} fireflies.")
    
    def generate_grass(self) -> None:
        """Generate grass patches."""
        if not self._check_bpy():
            return
        
        print(f"Generating {self.config.grass_patch_count} grass patches...")
        
        grass_gen = GrassGenerator(seed=self.config.seed + 500)
        
        self.grass_patches = grass_gen.generate_multiple(
            count=self.config.grass_patch_count,
            area_center=(0, 0, 0),
            area_radius=self.config.scene_radius
        )
        
        self.generators['grass'] = grass_gen
        print(f"Generated {len(self.grass_patches)} grass patches.")
    
    def setup_animations(self) -> None:
        """Set up all scene animations."""
        if not self._check_bpy() or not self.config.animation_enabled:
            return
        
        print("Setting up animations...")
        
        self.animation_controller = AnimationController(
            frame_start=1,
            frame_end=self.config.animation_frames,
            fps=self.config.animation_fps
        )
        self.animation_controller.set_seed(self.config.seed)
        
        # Configure scene animation settings
        self.animation_controller.setup_scene_animation()
        
        # Animate trees with wind
        if self.trees:
            self.animation_controller.animate_trees_wind(
                self.trees, 
                wind_strength=self.config.wind_strength
            )
        
        # Animate glowing mushrooms
        if self.mushrooms:
            self.animation_controller.animate_mushroom_glow(self.mushrooms)
        
        # Smooth all keyframes
        self.animation_controller.smooth_all_keyframes()
        
        print("Animations setup complete.")
    
    def setup_camera(self, animate: bool = True) -> 'bpy.types.Object':
        """
        Set up scene camera with optional animation.
        
        Args:
            animate: Whether to animate camera movement
            
        Returns:
            Camera object
        """
        if not self._check_bpy():
            return None
        
        print("Setting up camera...")
        
        if animate and self.animation_controller:
            camera = self.animation_controller.create_camera_path(
                center=(0, 0, 0),
                radius=self.config.scene_radius + 5,
                height=6,
                look_at=(0, 0, 1)
            )
        else:
            # Create static camera
            camera_data = bpy.data.cameras.new('MainCamera')
            camera = bpy.data.objects.new('MainCamera', camera_data)
            bpy.context.collection.objects.link(camera)
            
            camera.location = (self.config.scene_radius + 5, -5, 6)
            camera.rotation_euler = (1.1, 0, 0.8)
            
            bpy.context.scene.camera = camera
        
        print("Camera setup complete.")
        return camera
    
    def generate_full_scene(self, clear_existing: bool = True) -> None:
        """
        Generate the complete procedural scene.
        
        This is the main method that creates the entire forest scene.
        
        Args:
            clear_existing: Whether to clear existing scene objects
        """
        if not self._check_bpy():
            return
        
        print("=" * 50)
        print("MYSTICAL FOREST - Procedural Scene Generation")
        print(f"Seed: {self.config.seed}")
        print("=" * 50)
        
        # Clear scene if requested
        if clear_existing:
            self.clear_scene()
        
        # Setup collections for organization
        self.setup_collections()
        
        # Setup lighting
        self.setup_lighting()
        
        # Generate all scene elements
        self.generate_ground()
        self.generate_trees()
        self.generate_rocks()
        self.generate_crystals()
        self.generate_mushrooms()
        self.generate_grass()
        self.generate_fireflies()
        
        # Setup animations
        self.setup_animations()
        
        # Setup camera
        self.setup_camera(animate=self.config.animation_enabled)
        
        # Final scene setup
        self._finalize_scene()
        
        print("=" * 50)
        print("Scene generation complete!")
        print(f"Total trees: {len(self.trees)}")
        print(f"Total rocks: {len(self.rocks)}")
        print(f"Total crystals: {len(self.crystals)}")
        print(f"Total mushrooms: {len(self.mushrooms)}")
        print(f"Total grass patches: {len(self.grass_patches)}")
        print(f"Total fireflies: {len(self.fireflies)}")
        print("=" * 50)
    
    def _finalize_scene(self) -> None:
        """Finalize scene setup."""
        if not self._check_bpy():
            return
        
        # Set render engine to Cycles for best quality
        bpy.context.scene.render.engine = 'CYCLES'
        
        # Set viewport shading
        for area in bpy.context.screen.areas:
            if area.type == 'VIEW_3D':
                for space in area.spaces:
                    if space.type == 'VIEW_3D':
                        space.shading.type = 'MATERIAL'
        
        # Reset to frame 1
        bpy.context.scene.frame_set(1)
    
    def save_scene(self, filepath: str) -> None:
        """
        Save the scene as a .blend file.
        
        Args:
            filepath: Path to save the .blend file
        """
        if not self._check_bpy():
            return
        
        bpy.ops.wm.save_as_mainfile(filepath=filepath)
        print(f"Scene saved to: {filepath}")
    
    def save_config(self, filepath: str) -> None:
        """
        Save configuration to file.
        
        Args:
            filepath: Path to save configuration JSON
        """
        self.config.save_to_file(filepath)
        print(f"Configuration saved to: {filepath}")
    
    def get_scene_stats(self) -> dict:
        """
        Get statistics about the generated scene.
        
        Returns:
            Dictionary with scene statistics
        """
        return {
            'seed': self.config.seed,
            'trees': len(self.trees),
            'rocks': len(self.rocks),
            'crystals': len(self.crystals),
            'mushrooms': len(self.mushrooms),
            'grass_patches': len(self.grass_patches),
            'fireflies': len(self.fireflies),
            'animation_frames': self.config.animation_frames if self.config.animation_enabled else 0
        }
