"""
firefly.py - Procedural Firefly Generator with Animation

This module creates animated firefly particles that float around
the scene with glowing emission materials.
"""

import math
import random

try:
    import bpy  # type: ignore
    from mathutils import Vector  # type: ignore
    BPY_AVAILABLE = True
except ImportError:
    BPY_AVAILABLE = False

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.base_object import BaseProceduralObject, ProceduralUtils
from core.materials import MaterialGenerator


class FireflyGenerator(BaseProceduralObject):
    """
    Procedural firefly generator with animated movement.
    
    Creates small glowing spheres that:
    - Float in random patterns
    - Pulsate in brightness
    - Move along procedural paths
    
    Attributes:
        glow_color (tuple): Base emission color
        glow_intensity (float): Emission strength
        size (float): Firefly size
        animation_frames (int): Number of animation frames
    """
    
    def __init__(self, seed: int | None = None, glow_color: tuple = (1.0, 0.9, 0.3, 1.0)):
        """
        Initialize firefly generator.
        
        Args:
            seed: Random seed
            glow_color: RGBA color for the glow
        """
        super().__init__(name="Firefly", seed=seed)
        self.glow_color = glow_color
        self.glow_intensity = 10.0
        self.size = 0.03
        self.animation_frames = 250
        self.material_gen = MaterialGenerator(seed=seed)
    
    def _create_firefly_mesh(self, position: tuple) -> 'bpy.types.Object':
        """
        Create a single firefly mesh.
        
        Args:
            position: World position
            
        Returns:
            Blender object
        """
        if not BPY_AVAILABLE:
            return None
        
        bpy.ops.mesh.primitive_uv_sphere_add(
            radius=self.size,
            segments=8,
            ring_count=6,
            location=position
        )
        firefly = bpy.context.active_object
        firefly.name = f"{self.name}_{len(self.created_objects)}"
        
        # Apply glowing material
        firefly_mat = self.material_gen.create_firefly_material(
            color=self.glow_color,
            intensity=self.glow_intensity
        )
        self.assign_material(firefly, firefly_mat)
        
        return firefly
    
    def _animate_firefly(self, obj, start_pos: tuple, 
                         flight_radius: float = 1.0,
                         bob_height: float = 0.5) -> None:
        """
        Add floating animation to a firefly.
        
        Creates a looping flight path with:
        - Circular horizontal movement
        - Vertical bobbing
        - Random speed variations
        
        Args:
            obj: Blender object to animate
            start_pos: Starting position
            flight_radius: Radius of circular flight path
            bob_height: Amplitude of vertical bobbing
        """
        if not BPY_AVAILABLE or obj is None:
            return
        
        # Animation parameters
        speed = self._random.uniform(0.5, 1.5)
        phase_offset = self._random.uniform(0, 2 * math.pi)
        bob_speed = self._random.uniform(1.5, 3.0)
        bob_phase = self._random.uniform(0, 2 * math.pi)
        
        # Direction randomization
        dir_x = self._random.choice([-1, 1])
        dir_y = self._random.choice([-1, 1])
        
        # Create keyframes
        for frame in range(0, self.animation_frames + 1, 5):  # Every 5 frames
            t = frame / self.animation_frames * 2 * math.pi
            
            # Circular path with noise
            x = start_pos[0] + math.cos(t * speed + phase_offset) * flight_radius * dir_x
            y = start_pos[1] + math.sin(t * speed + phase_offset) * flight_radius * dir_y
            
            # Vertical bobbing
            z = start_pos[2] + math.sin(t * bob_speed + bob_phase) * bob_height
            
            # Add some random wobble
            x += math.sin(t * 3) * 0.1
            y += math.cos(t * 4) * 0.1
            
            # Set keyframe
            obj.location = (x, y, z)
            obj.keyframe_insert(data_path="location", frame=frame)
        
        # Make animation loop smoothly
        if obj.animation_data and obj.animation_data.action:
            action = obj.animation_data.action
            # Blender 5.0+ uses layered actions with slots
            fcurves = []
            if hasattr(action, 'fcurves'):
                # Legacy API (Blender < 5.0)
                fcurves = action.fcurves
            elif hasattr(action, 'layers'):
                # New API (Blender 5.0+)
                for layer in action.layers:
                    for strip in layer.strips:
                        if hasattr(strip, 'channelbag'):
                            # Get channelbag for the action slot
                            slot = obj.animation_data.action_slot
                            if slot:
                                channelbag = strip.channelbag(slot)
                                if channelbag:
                                    fcurves = channelbag.fcurves
                                    break
            
            for fcurve in fcurves:
                for keyframe in fcurve.keyframe_points:
                    keyframe.interpolation = 'BEZIER'
                    keyframe.handle_left_type = 'AUTO'
                    keyframe.handle_right_type = 'AUTO'
    
    def _animate_glow_pulse(self, obj) -> None:
        """
        Add pulsating glow animation to firefly.
        
        Varies emission strength over time.
        
        Args:
            obj: Blender object with emission material
        """
        if not BPY_AVAILABLE or obj is None:
            return
        
        if not obj.data.materials:
            return
        
        material = obj.data.materials[0]
        if not material.use_nodes:
            return
        
        # Find emission node
        emission_node = None
        for node in material.node_tree.nodes:
            if node.type == 'EMISSION':
                emission_node = node
                break
        
        if emission_node is None:
            return
        
        # Animate emission strength
        pulse_speed = self._random.uniform(2, 4)
        pulse_phase = self._random.uniform(0, 2 * math.pi)
        
        for frame in range(0, self.animation_frames + 1, 3):
            t = frame / self.animation_frames * 2 * math.pi
            
            # Pulsating intensity
            intensity = self.glow_intensity * (0.5 + 0.5 * math.sin(t * pulse_speed + pulse_phase))
            
            emission_node.inputs['Strength'].default_value = intensity
            emission_node.inputs['Strength'].keyframe_insert(
                data_path="default_value", frame=frame
            )
    
    def generate(self, animate: bool = True) -> 'bpy.types.Object':
        """
        Generate a single animated firefly.
        
        Args:
            animate: Whether to add animation
            
        Returns:
            Blender object
        """
        if not BPY_AVAILABLE:
            print("Cannot generate firefly: bpy not available")
            return None
        
        ProceduralUtils.deselect_all()
        
        firefly = self._create_firefly_mesh(self.position)
        
        if firefly and animate:
            self._animate_firefly(
                firefly, 
                self.position,
                flight_radius=self._random.uniform(0.3, 1.0),
                bob_height=self._random.uniform(0.2, 0.5)
            )
            self._animate_glow_pulse(firefly)
        
        if firefly:
            self.created_objects.append(firefly)
        
        return firefly
    
    def generate_multiple(self, count: int, area_center: tuple = (0, 0, 0),
                         area_radius: float = 5.0,
                         height_range: tuple = (1.0, 3.0),
                         animate: bool = True) -> list:
        """
        Generate multiple animated fireflies.
        
        Args:
            count: Number of fireflies
            area_center: Center of distribution area
            area_radius: Horizontal distribution radius
            height_range: (min, max) height above ground
            animate: Whether to add animation
            
        Returns:
            List of firefly objects
        """
        if not BPY_AVAILABLE:
            return []
        
        fireflies = []
        
        # Color variations for fireflies
        colors = [
            (1.0, 0.9, 0.3, 1.0),   # Yellow
            (0.8, 1.0, 0.4, 1.0),   # Yellow-green
            (0.4, 1.0, 0.8, 1.0),   # Cyan (magical)
            (1.0, 0.7, 0.3, 1.0),   # Orange
        ]
        
        for i in range(count):
            # Random position
            angle = self._random.uniform(0, 2 * math.pi)
            dist = self._random.uniform(0, area_radius)
            height = self._random.uniform(height_range[0], height_range[1])
            
            pos = (
                area_center[0] + math.cos(angle) * dist,
                area_center[1] + math.sin(angle) * dist,
                area_center[2] + height
            )
            
            # Random color and intensity
            self.glow_color = self.random_choice(colors)
            self.glow_intensity = self._random.uniform(5.0, 15.0)
            self.size = self._random.uniform(0.02, 0.05)
            
            # Update seed for variation
            self.set_seed(self.seed + i)
            
            self.set_transform(position=pos)
            firefly = self.generate(animate=animate)
            
            if firefly:
                self.add_to_collection(firefly, "Fireflies")
                fireflies.append(firefly)
        
        return fireflies


class FireflySwarm:
    """
    Manager class for creating and controlling firefly swarms.
    
    Handles coordinated movement and behavior for groups of fireflies.
    """
    
    def __init__(self, seed: int | None = None):
        """
        Initialize firefly swarm manager.
        
        Args:
            seed: Random seed for swarm behavior
        """
        self.seed = seed if seed is not None else random.randint(0, 999999)
        self._random = random.Random(self.seed)
        self.fireflies = []
        self.generators = []
    
    def create_swarm(self, count: int, center: tuple = (0, 0, 2),
                    spread: float = 3.0, animate: bool = True) -> list:
        """
        Create a swarm of fireflies.
        
        Args:
            count: Number of fireflies in swarm
            center: Center point of swarm
            spread: Spread radius
            animate: Whether to animate
            
        Returns:
            List of firefly objects
        """
        if not BPY_AVAILABLE:
            return []
        
        generator = FireflyGenerator(seed=self.seed)
        self.generators.append(generator)
        
        fireflies = generator.generate_multiple(
            count=count,
            area_center=center,
            area_radius=spread,
            height_range=(center[2] - 1, center[2] + 1),
            animate=animate
        )
        
        self.fireflies.extend(fireflies)
        return fireflies
    
    def cleanup(self) -> None:
        """Remove all fireflies in the swarm."""
        for generator in self.generators:
            generator.cleanup()
        self.fireflies.clear()
        self.generators.clear()
