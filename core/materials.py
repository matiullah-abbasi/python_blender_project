"""
materials.py - Procedural Material Generation

This module handles the creation of procedural materials for all scene objects.
Materials are created using Blender's node-based shader system for realistic
and stylized visual effects.
"""

import random
import math

try:
    import bpy
    from mathutils import Color
    BPY_AVAILABLE = True
except ImportError:
    BPY_AVAILABLE = False


class MaterialGenerator:
    """
    Generates procedural materials for scene objects.
    
    Creates various material types including:
    - Organic materials (bark, leaves, grass, mushroom caps)
    - Mineral materials (rocks, crystals)
    - Emission materials (fireflies, glowing elements)
    - Ground materials (dirt, moss)
    
    Uses node-based materials for complex visual effects.
    
    Attributes:
        seed (int): Random seed for color/property variations
        materials_cache (dict): Cache of created materials for reuse
    """
    
    def __init__(self, seed: int | None = None):
        """
        Initialize the material generator.
        
        Args:
            seed: Random seed for reproducible materials
        """
        self.seed = seed if seed is not None else random.randint(0, 999999)
        self._random = random.Random(self.seed)
        self.materials_cache = {}
        
    def _get_or_create_material(self, name: str, create_func) -> 'bpy.types.Material':
        """
        Get a cached material or create a new one.
        
        Args:
            name: Material name
            create_func: Function to create the material if not cached
            
        Returns:
            Blender material object
        """
        if not BPY_AVAILABLE:
            return None
            
        if name in self.materials_cache:
            return self.materials_cache[name]
        
        # Check if material already exists in Blender
        if name in bpy.data.materials:
            material = bpy.data.materials[name]
        else:
            material = create_func()
            
        self.materials_cache[name] = material
        return material
    
    def create_bark_material(self, color_variation: float = 0.2) -> 'bpy.types.Material':
        """
        Create a procedural bark material for trees.
        
        Features brownish base color with noise-based variation
        to simulate natural bark texture.
        
        Args:
            color_variation: Amount of color randomization (0-1)
            
        Returns:
            Blender material for tree bark
        """
        if not BPY_AVAILABLE:
            return None
            
        name = f"Bark_Material_{self.seed}"
        
        def create():
            mat = bpy.data.materials.new(name=name)
            mat.use_nodes = True
            nodes = mat.node_tree.nodes
            links = mat.node_tree.links
            
            # Clear default nodes
            nodes.clear()
            
            # Create nodes
            output = nodes.new('ShaderNodeOutputMaterial')
            output.location = (400, 0)
            
            principled = nodes.new('ShaderNodeBsdfPrincipled')
            principled.location = (100, 0)
            
            noise = nodes.new('ShaderNodeTexNoise')
            noise.location = (-300, 0)
            noise.inputs['Scale'].default_value = 15.0
            noise.inputs['Detail'].default_value = 8.0
            
            color_ramp = nodes.new('ShaderNodeValToRGB')
            color_ramp.location = (-100, 0)
            
            # Set bark colors (brown tones)
            base_brown = (0.15 + self._random.uniform(-0.05, 0.05) * color_variation,
                         0.08 + self._random.uniform(-0.03, 0.03) * color_variation,
                         0.04 + self._random.uniform(-0.02, 0.02) * color_variation,
                         1.0)
            dark_brown = (0.05 + self._random.uniform(-0.02, 0.02) * color_variation,
                         0.025 + self._random.uniform(-0.01, 0.01) * color_variation,
                         0.01,
                         1.0)
            
            color_ramp.color_ramp.elements[0].color = dark_brown
            color_ramp.color_ramp.elements[1].color = base_brown
            
            # Connect nodes
            links.new(noise.outputs['Fac'], color_ramp.inputs['Fac'])
            links.new(color_ramp.outputs['Color'], principled.inputs['Base Color'])
            links.new(principled.outputs['BSDF'], output.inputs['Surface'])
            
            # Set roughness
            principled.inputs['Roughness'].default_value = 0.9
            
            return mat
        
        return self._get_or_create_material(name, create)
    
    def create_leaf_material(self, hue_variation: float = 0.1) -> 'bpy.types.Material':
        """
        Create a procedural leaf material for trees.
        
        Features green base color with subsurface scattering
        for realistic leaf appearance.
        
        Args:
            hue_variation: Amount of green hue variation
            
        Returns:
            Blender material for leaves
        """
        if not BPY_AVAILABLE:
            return None
            
        name = f"Leaf_Material_{self.seed}_{hue_variation:.2f}"
        
        def create():
            mat = bpy.data.materials.new(name=name)
            mat.use_nodes = True
            nodes = mat.node_tree.nodes
            links = mat.node_tree.links
            
            nodes.clear()
            
            output = nodes.new('ShaderNodeOutputMaterial')
            output.location = (400, 0)
            
            principled = nodes.new('ShaderNodeBsdfPrincipled')
            principled.location = (100, 0)
            
            # Randomize green color
            green_value = 0.4 + self._random.uniform(-hue_variation, hue_variation)
            red_value = 0.1 + self._random.uniform(0, 0.15)
            
            principled.inputs['Base Color'].default_value = (red_value, green_value, 0.05, 1.0)
            principled.inputs['Roughness'].default_value = 0.6
            principled.inputs['Subsurface Weight'].default_value = 0.3
            principled.inputs['Subsurface Radius'].default_value = (0.1, 0.2, 0.05)
            
            links.new(principled.outputs['BSDF'], output.inputs['Surface'])
            
            return mat
        
        return self._get_or_create_material(name, create)
    
    def create_rock_material(self, rock_type: str = 'granite') -> 'bpy.types.Material':
        """
        Create a procedural rock material.
        
        Supports different rock types with varying colors and textures.
        
        Args:
            rock_type: Type of rock ('granite', 'moss_covered', 'dark')
            
        Returns:
            Blender material for rocks
        """
        if not BPY_AVAILABLE:
            return None
            
        name = f"Rock_Material_{rock_type}_{self.seed}"
        
        def create():
            mat = bpy.data.materials.new(name=name)
            mat.use_nodes = True
            nodes = mat.node_tree.nodes
            links = mat.node_tree.links
            
            nodes.clear()
            
            output = nodes.new('ShaderNodeOutputMaterial')
            output.location = (600, 0)
            
            principled = nodes.new('ShaderNodeBsdfPrincipled')
            principled.location = (300, 0)
            
            noise = nodes.new('ShaderNodeTexNoise')
            noise.location = (-200, 100)
            noise.inputs['Scale'].default_value = 8.0
            noise.inputs['Detail'].default_value = 6.0
            
            voronoi = nodes.new('ShaderNodeTexVoronoi')
            voronoi.location = (-200, -100)
            voronoi.inputs['Scale'].default_value = 5.0
            
            mix_rgb = nodes.new('ShaderNodeMix')
            mix_rgb.data_type = 'RGBA'
            mix_rgb.location = (0, 0)
            mix_rgb.inputs['Factor'].default_value = 0.5
            
            # Set colors based on rock type
            if rock_type == 'granite':
                color1 = (0.3, 0.28, 0.27, 1.0)
                color2 = (0.5, 0.48, 0.45, 1.0)
                roughness = 0.7
            elif rock_type == 'moss_covered':
                color1 = (0.15, 0.25, 0.1, 1.0)
                color2 = (0.3, 0.35, 0.25, 1.0)
                roughness = 0.85
            else:  # dark
                color1 = (0.1, 0.1, 0.12, 1.0)
                color2 = (0.2, 0.2, 0.22, 1.0)
                roughness = 0.6
            
            mix_rgb.inputs['A'].default_value = color1
            mix_rgb.inputs['B'].default_value = color2
            
            links.new(noise.outputs['Fac'], mix_rgb.inputs['Factor'])
            links.new(mix_rgb.outputs['Result'], principled.inputs['Base Color'])
            links.new(voronoi.outputs['Distance'], principled.inputs['Roughness'])
            links.new(principled.outputs['BSDF'], output.inputs['Surface'])
            
            principled.inputs['Roughness'].default_value = roughness
            
            return mat
        
        return self._get_or_create_material(name, create)
    
    def create_mushroom_cap_material(self, color_scheme: str = 'red') -> 'bpy.types.Material':
        """
        Create a procedural mushroom cap material.
        
        Features vibrant colors with subtle spots pattern.
        
        Args:
            color_scheme: Color scheme ('red', 'brown', 'purple', 'glowing')
            
        Returns:
            Blender material for mushroom caps
        """
        if not BPY_AVAILABLE:
            return None
            
        name = f"Mushroom_Cap_{color_scheme}_{self.seed}"
        
        def create():
            mat = bpy.data.materials.new(name=name)
            mat.use_nodes = True
            nodes = mat.node_tree.nodes
            links = mat.node_tree.links
            
            nodes.clear()
            
            output = nodes.new('ShaderNodeOutputMaterial')
            output.location = (600, 0)
            
            principled = nodes.new('ShaderNodeBsdfPrincipled')
            principled.location = (300, 0)
            
            # Color schemes for different mushroom types
            color_schemes = {
                'red': ((0.7, 0.1, 0.05, 1.0), (0.9, 0.85, 0.8, 1.0)),
                'brown': ((0.35, 0.2, 0.1, 1.0), (0.5, 0.4, 0.3, 1.0)),
                'purple': ((0.4, 0.1, 0.5, 1.0), (0.6, 0.5, 0.7, 1.0)),
                'glowing': ((0.1, 0.8, 0.6, 1.0), (0.2, 0.9, 0.8, 1.0))
            }
            
            base_color, spot_color = color_schemes.get(color_scheme, color_schemes['red'])
            
            # Add spots pattern using voronoi
            voronoi = nodes.new('ShaderNodeTexVoronoi')
            voronoi.location = (-200, 0)
            voronoi.inputs['Scale'].default_value = 20.0
            voronoi.feature = 'DISTANCE_TO_EDGE'
            
            color_ramp = nodes.new('ShaderNodeValToRGB')
            color_ramp.location = (0, 0)
            color_ramp.color_ramp.elements[0].position = 0.0
            color_ramp.color_ramp.elements[0].color = base_color
            color_ramp.color_ramp.elements[1].position = 0.15
            color_ramp.color_ramp.elements[1].color = spot_color
            
            links.new(voronoi.outputs['Distance'], color_ramp.inputs['Fac'])
            links.new(color_ramp.outputs['Color'], principled.inputs['Base Color'])
            links.new(principled.outputs['BSDF'], output.inputs['Surface'])
            
            principled.inputs['Roughness'].default_value = 0.4
            
            # Add emission for glowing mushrooms
            if color_scheme == 'glowing':
                principled.inputs['Emission Color'].default_value = (0.1, 0.8, 0.6, 1.0)
                principled.inputs['Emission Strength'].default_value = 2.0
            
            return mat
        
        return self._get_or_create_material(name, create)
    
    def create_mushroom_stem_material(self) -> 'bpy.types.Material':
        """
        Create a material for mushroom stems.
        
        Features off-white color with subtle texture.
        
        Returns:
            Blender material for mushroom stems
        """
        if not BPY_AVAILABLE:
            return None
            
        name = f"Mushroom_Stem_{self.seed}"
        
        def create():
            mat = bpy.data.materials.new(name=name)
            mat.use_nodes = True
            nodes = mat.node_tree.nodes
            links = mat.node_tree.links
            
            nodes.clear()
            
            output = nodes.new('ShaderNodeOutputMaterial')
            output.location = (400, 0)
            
            principled = nodes.new('ShaderNodeBsdfPrincipled')
            principled.location = (100, 0)
            
            principled.inputs['Base Color'].default_value = (0.9, 0.88, 0.82, 1.0)
            principled.inputs['Roughness'].default_value = 0.7
            principled.inputs['Subsurface Weight'].default_value = 0.2
            
            links.new(principled.outputs['BSDF'], output.inputs['Surface'])
            
            return mat
        
        return self._get_or_create_material(name, create)
    
    def create_firefly_material(self, color: tuple = (1.0, 0.9, 0.3, 1.0),
                                intensity: float = 10.0) -> 'bpy.types.Material':
        """
        Create a glowing emission material for fireflies.
        
        Args:
            color: RGBA color tuple for the glow
            intensity: Emission strength
            
        Returns:
            Blender material for fireflies
        """
        if not BPY_AVAILABLE:
            return None
            
        name = f"Firefly_Material_{self.seed}_{intensity:.1f}"
        
        def create():
            mat = bpy.data.materials.new(name=name)
            mat.use_nodes = True
            nodes = mat.node_tree.nodes
            links = mat.node_tree.links
            
            nodes.clear()
            
            output = nodes.new('ShaderNodeOutputMaterial')
            output.location = (400, 0)
            
            emission = nodes.new('ShaderNodeEmission')
            emission.location = (100, 0)
            emission.inputs['Color'].default_value = color
            emission.inputs['Strength'].default_value = intensity
            
            links.new(emission.outputs['Emission'], output.inputs['Surface'])
            
            return mat
        
        return self._get_or_create_material(name, create)
    
    def create_grass_material(self) -> 'bpy.types.Material':
        """
        Create a procedural grass material.
        
        Features varied green tones for natural appearance.
        
        Returns:
            Blender material for grass
        """
        if not BPY_AVAILABLE:
            return None
            
        name = f"Grass_Material_{self.seed}"
        
        def create():
            mat = bpy.data.materials.new(name=name)
            mat.use_nodes = True
            nodes = mat.node_tree.nodes
            links = mat.node_tree.links
            
            nodes.clear()
            
            output = nodes.new('ShaderNodeOutputMaterial')
            output.location = (400, 0)
            
            principled = nodes.new('ShaderNodeBsdfPrincipled')
            principled.location = (100, 0)
            
            # Grass green with variation
            green = 0.35 + self._random.uniform(-0.1, 0.1)
            principled.inputs['Base Color'].default_value = (0.15, green, 0.05, 1.0)
            principled.inputs['Roughness'].default_value = 0.8
            principled.inputs['Subsurface Weight'].default_value = 0.2
            
            links.new(principled.outputs['BSDF'], output.inputs['Surface'])
            
            return mat
        
        return self._get_or_create_material(name, create)
    
    def create_ground_material(self) -> 'bpy.types.Material':
        """
        Create a procedural ground/dirt material.
        
        Features earthy brown tones with noise texture.
        
        Returns:
            Blender material for ground
        """
        if not BPY_AVAILABLE:
            return None
            
        name = f"Ground_Material_{self.seed}"
        
        def create():
            mat = bpy.data.materials.new(name=name)
            mat.use_nodes = True
            nodes = mat.node_tree.nodes
            links = mat.node_tree.links
            
            nodes.clear()
            
            output = nodes.new('ShaderNodeOutputMaterial')
            output.location = (600, 0)
            
            principled = nodes.new('ShaderNodeBsdfPrincipled')
            principled.location = (300, 0)
            
            noise = nodes.new('ShaderNodeTexNoise')
            noise.location = (-200, 0)
            noise.inputs['Scale'].default_value = 5.0
            noise.inputs['Detail'].default_value = 10.0
            
            color_ramp = nodes.new('ShaderNodeValToRGB')
            color_ramp.location = (0, 0)
            
            # Earth tones
            color_ramp.color_ramp.elements[0].color = (0.1, 0.08, 0.05, 1.0)
            color_ramp.color_ramp.elements[1].color = (0.2, 0.15, 0.08, 1.0)
            
            # Add moss patches
            moss_element = color_ramp.color_ramp.elements.new(0.7)
            moss_element.color = (0.12, 0.18, 0.08, 1.0)
            
            links.new(noise.outputs['Fac'], color_ramp.inputs['Fac'])
            links.new(color_ramp.outputs['Color'], principled.inputs['Base Color'])
            links.new(principled.outputs['BSDF'], output.inputs['Surface'])
            
            principled.inputs['Roughness'].default_value = 0.95
            
            return mat
        
        return self._get_or_create_material(name, create)
    
    def create_crystal_material(self, color: tuple = (0.5, 0.8, 1.0, 1.0)) -> 'bpy.types.Material':
        """
        Create a glass-like crystal material.
        
        Features transparency, refraction, and subtle glow.
        
        Args:
            color: RGBA color tuple for the crystal
            
        Returns:
            Blender material for crystals
        """
        if not BPY_AVAILABLE:
            return None
            
        name = f"Crystal_Material_{self.seed}"
        
        def create():
            mat = bpy.data.materials.new(name=name)
            mat.use_nodes = True
            nodes = mat.node_tree.nodes
            links = mat.node_tree.links
            
            nodes.clear()
            
            output = nodes.new('ShaderNodeOutputMaterial')
            output.location = (400, 0)
            
            principled = nodes.new('ShaderNodeBsdfPrincipled')
            principled.location = (100, 0)
            
            principled.inputs['Base Color'].default_value = color
            principled.inputs['Roughness'].default_value = 0.1
            principled.inputs['Transmission Weight'].default_value = 0.9
            principled.inputs['IOR'].default_value = 1.45
            principled.inputs['Emission Color'].default_value = color
            principled.inputs['Emission Strength'].default_value = 0.5
            
            links.new(principled.outputs['BSDF'], output.inputs['Surface'])
            
            return mat
        
        return self._get_or_create_material(name, create)
    
    def cleanup_unused_materials(self) -> int:
        """
        Remove all unused materials from the scene.
        
        Returns:
            Number of materials removed
        """
        if not BPY_AVAILABLE:
            return 0
            
        removed = 0
        for mat in bpy.data.materials:
            if mat.users == 0:
                bpy.data.materials.remove(mat)
                removed += 1
        
        self.materials_cache.clear()
        return removed
