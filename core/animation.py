"""
animation.py - Animation Controller Module

This module handles all animation-related functionality including:
- Keyframe animation for object properties
- Wind animation for foliage
- Camera animations
- Scene-wide animation management
"""

import math
import random

try:
    import bpy
    from mathutils import Vector, Euler
    BPY_AVAILABLE = True
except ImportError:
    BPY_AVAILABLE = False


class AnimationController:
    """
    Controller for managing scene animations.
    
    Provides methods for:
    - Creating keyframe animations
    - Wind effects on foliage
    - Object oscillation and rotation
    - Camera path animation
    
    Attributes:
        frame_start (int): Animation start frame
        frame_end (int): Animation end frame
        fps (int): Frames per second
    """
    
    def __init__(self, frame_start: int = 1, frame_end: int = 250, fps: int = 24):
        """
        Initialize animation controller.
        
        Args:
            frame_start: First frame of animation
            frame_end: Last frame of animation
            fps: Frames per second
        """
        self.frame_start = frame_start
        self.frame_end = frame_end
        self.fps = fps
        self._random = random.Random()
    
    def set_seed(self, seed: int) -> None:
        """Set random seed for animation variations."""
        self._random = random.Random(seed)
    
    def setup_scene_animation(self) -> None:
        """
        Configure scene animation settings.
        
        Sets up frame range and FPS for the scene.
        """
        if not BPY_AVAILABLE:
            return
        
        scene = bpy.context.scene
        scene.frame_start = self.frame_start
        scene.frame_end = self.frame_end
        scene.render.fps = self.fps
        scene.frame_set(self.frame_start)
    
    def animate_rotation(self, obj, axis: str = 'Z', 
                        speed: float = 1.0,
                        oscillate: bool = False,
                        amplitude: float = 0.5) -> None:
        """
        Add rotation animation to an object.
        
        Args:
            obj: Blender object to animate
            axis: Rotation axis ('X', 'Y', 'Z')
            speed: Rotation speed multiplier
            oscillate: If True, oscillate instead of continuous rotation
            amplitude: Oscillation amplitude in radians
        """
        if not BPY_AVAILABLE or obj is None:
            return
        
        axis_index = {'X': 0, 'Y': 1, 'Z': 2}[axis.upper()]
        
        for frame in range(self.frame_start, self.frame_end + 1, 5):
            t = (frame - self.frame_start) / (self.frame_end - self.frame_start)
            
            if oscillate:
                # Oscillating rotation
                angle = math.sin(t * 2 * math.pi * speed) * amplitude
            else:
                # Continuous rotation
                angle = t * 2 * math.pi * speed
            
            rotation = list(obj.rotation_euler)
            rotation[axis_index] = angle
            obj.rotation_euler = Euler(rotation)
            obj.keyframe_insert(data_path="rotation_euler", frame=frame)
    
    def animate_scale_pulse(self, obj, min_scale: float = 0.9,
                           max_scale: float = 1.1,
                           speed: float = 2.0) -> None:
        """
        Add pulsating scale animation.
        
        Args:
            obj: Blender object to animate
            min_scale: Minimum scale factor
            max_scale: Maximum scale factor
            speed: Pulse speed
        """
        if not BPY_AVAILABLE or obj is None:
            return
        
        base_scale = Vector(obj.scale)
        
        for frame in range(self.frame_start, self.frame_end + 1, 3):
            t = (frame - self.frame_start) / (self.frame_end - self.frame_start)
            
            # Pulsating scale factor
            pulse = min_scale + (max_scale - min_scale) * (0.5 + 0.5 * math.sin(t * 2 * math.pi * speed))
            
            obj.scale = base_scale * pulse
            obj.keyframe_insert(data_path="scale", frame=frame)
    
    def animate_wind_sway(self, obj, strength: float = 0.2,
                         speed: float = 1.0,
                         phase: float | None = None) -> None:
        """
        Add wind sway animation to foliage objects.
        
        Creates natural-looking swaying motion.
        
        Args:
            obj: Blender object (tree, grass, etc.)
            strength: Sway amplitude
            speed: Sway speed
            phase: Phase offset (random if None)
        """
        if not BPY_AVAILABLE or obj is None:
            return
        
        if phase is None:
            phase = self._random.uniform(0, 2 * math.pi)
        
        base_rotation = list(obj.rotation_euler)
        
        for frame in range(self.frame_start, self.frame_end + 1, 2):
            t = (frame - self.frame_start) / (self.frame_end - self.frame_start)
            
            # Multi-frequency sway for natural look
            sway_x = math.sin(t * 2 * math.pi * speed + phase) * strength
            sway_x += math.sin(t * 2 * math.pi * speed * 2.3 + phase) * strength * 0.3
            
            sway_y = math.cos(t * 2 * math.pi * speed * 0.7 + phase) * strength * 0.5
            
            obj.rotation_euler = Euler((
                base_rotation[0] + sway_x,
                base_rotation[1] + sway_y,
                base_rotation[2]
            ))
            obj.keyframe_insert(data_path="rotation_euler", frame=frame)
    
    def animate_bobbing(self, obj, amplitude: float = 0.2,
                       speed: float = 1.5,
                       phase: float | None = None) -> None:
        """
        Add vertical bobbing animation.
        
        Args:
            obj: Blender object
            amplitude: Vertical movement amplitude
            speed: Bobbing speed
            phase: Phase offset (random if None)
        """
        if not BPY_AVAILABLE or obj is None:
            return
        
        if phase is None:
            phase = self._random.uniform(0, 2 * math.pi)
        
        base_z = obj.location.z
        
        for frame in range(self.frame_start, self.frame_end + 1, 3):
            t = (frame - self.frame_start) / (self.frame_end - self.frame_start)
            
            offset = math.sin(t * 2 * math.pi * speed + phase) * amplitude
            
            obj.location.z = base_z + offset
            obj.keyframe_insert(data_path="location", index=2, frame=frame)
    
    def animate_color_shift(self, material, start_color: tuple,
                           end_color: tuple, speed: float = 0.5) -> None:
        """
        Animate material color change.
        
        Args:
            material: Blender material with Principled BSDF
            start_color: Starting RGBA color
            end_color: Ending RGBA color
            speed: Transition speed
        """
        if not BPY_AVAILABLE or material is None:
            return
        
        if not material.use_nodes:
            return
        
        # Find principled BSDF node
        principled = None
        for node in material.node_tree.nodes:
            if node.type == 'BSDF_PRINCIPLED':
                principled = node
                break
        
        if principled is None:
            return
        
        for frame in range(self.frame_start, self.frame_end + 1, 5):
            t = (frame - self.frame_start) / (self.frame_end - self.frame_start)
            
            # Oscillate between colors
            factor = 0.5 + 0.5 * math.sin(t * 2 * math.pi * speed)
            
            color = tuple(
                start_color[i] + (end_color[i] - start_color[i]) * factor
                for i in range(4)
            )
            
            principled.inputs['Base Color'].default_value = color
            principled.inputs['Base Color'].keyframe_insert(
                data_path="default_value", frame=frame
            )
    
    def create_camera_path(self, center: tuple = (0, 0, 0),
                          radius: float = 15.0,
                          height: float = 5.0,
                          look_at: tuple = (0, 0, 1)) -> 'bpy.types.Object':
        """
        Create animated camera orbiting the scene.
        
        Args:
            center: Center point to orbit around
            radius: Orbit radius
            height: Camera height
            look_at: Point camera looks at
            
        Returns:
            Camera object
        """
        if not BPY_AVAILABLE:
            return None
        
        # Create camera if it doesn't exist
        if 'AnimatedCamera' in bpy.data.objects:
            camera_obj = bpy.data.objects['AnimatedCamera']
        else:
            camera_data = bpy.data.cameras.new('AnimatedCamera')
            camera_obj = bpy.data.objects.new('AnimatedCamera', camera_data)
            bpy.context.collection.objects.link(camera_obj)
        
        # Create empty for camera to track
        if 'CameraTarget' in bpy.data.objects:
            target = bpy.data.objects['CameraTarget']
        else:
            bpy.ops.object.empty_add(type='PLAIN_AXES', location=look_at)
            target = bpy.context.active_object
            target.name = 'CameraTarget'
        
        # Add track-to constraint
        track = camera_obj.constraints.new(type='TRACK_TO')
        track.target = target
        track.track_axis = 'TRACK_NEGATIVE_Z'
        track.up_axis = 'UP_Y'
        
        # Animate camera position
        for frame in range(self.frame_start, self.frame_end + 1, 5):
            t = (frame - self.frame_start) / (self.frame_end - self.frame_start)
            angle = t * 2 * math.pi * 0.5  # Half orbit
            
            x = center[0] + math.cos(angle) * radius
            y = center[1] + math.sin(angle) * radius
            z = center[2] + height + math.sin(t * math.pi) * 2  # Slight vertical movement
            
            camera_obj.location = (x, y, z)
            camera_obj.keyframe_insert(data_path="location", frame=frame)
        
        # Set as active camera
        bpy.context.scene.camera = camera_obj
        
        return camera_obj
    
    def animate_trees_wind(self, trees: list, wind_strength: float = 0.15) -> None:
        """
        Apply wind animation to multiple trees.
        
        Args:
            trees: List of tree parent objects
            wind_strength: Base wind strength
        """
        if not BPY_AVAILABLE:
            return
        
        for i, tree in enumerate(trees):
            if tree is None:
                continue
            
            # Vary parameters per tree
            strength = wind_strength * self._random.uniform(0.7, 1.3)
            speed = self._random.uniform(0.8, 1.2)
            phase = self._random.uniform(0, 2 * math.pi)
            
            self.animate_wind_sway(tree, strength=strength, speed=speed, phase=phase)
    
    def animate_mushroom_glow(self, mushrooms: list) -> None:
        """
        Animate glowing mushroom emission.
        
        Args:
            mushrooms: List of mushroom parent objects
        """
        if not BPY_AVAILABLE:
            return
        
        for mushroom in mushrooms:
            if mushroom is None:
                continue
            
            # Find cap object and its material
            for child in mushroom.children:
                if 'Cap' in child.name and child.data.materials:
                    mat = child.data.materials[0]
                    
                    # Only animate glowing mushrooms
                    if 'glowing' in mat.name.lower():
                        self._animate_emission_pulse(mat)
    
    def _animate_emission_pulse(self, material) -> None:
        """
        Animate emission strength pulsing.
        
        Args:
            material: Blender material with emission
        """
        if not material.use_nodes:
            return
        
        # Find principled node
        principled = None
        for node in material.node_tree.nodes:
            if node.type == 'BSDF_PRINCIPLED':
                principled = node
                break
        
        if principled is None:
            return
        
        base_strength = principled.inputs['Emission Strength'].default_value
        
        for frame in range(self.frame_start, self.frame_end + 1, 3):
            t = (frame - self.frame_start) / (self.frame_end - self.frame_start)
            
            # Pulsating emission
            pulse = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 2)
            strength = base_strength * (0.5 + pulse * 0.5)
            
            principled.inputs['Emission Strength'].default_value = strength
            principled.inputs['Emission Strength'].keyframe_insert(
                data_path="default_value", frame=frame
            )
    
    def smooth_all_keyframes(self) -> None:
        """
        Apply smooth interpolation to all animation curves.
        """
        if not BPY_AVAILABLE:
            return
        
        for obj in bpy.data.objects:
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
                                slot = obj.animation_data.action_slot
                                if slot:
                                    channelbag = strip.channelbag(slot)
                                    if channelbag:
                                        fcurves = channelbag.fcurves
                                        break
                
                for fcurve in fcurves:
                    for keyframe in fcurve.keyframe_points:
                        keyframe.interpolation = 'BEZIER'
                        keyframe.handle_left_type = 'AUTO_CLAMPED'
                        keyframe.handle_right_type = 'AUTO_CLAMPED'
