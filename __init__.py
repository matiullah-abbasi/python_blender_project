"""
Mystical Forest - Procedural 3D Scene Generation System

A procedural scene generation system using Blender's Python API (bpy)
that creates magical forest environments with animated elements.

This package provides:
- Procedural generators for trees, rocks, mushrooms, fireflies, etc.
- Node-based material generation
- Animation controllers for wind, camera, and effects
- Scene management and configuration

Usage:
    Run main.py inside Blender to generate the scene.
    
Example:
    # Inside Blender's Python console or script editor
    import mystical_forest
    mystical_forest.generate_scene(seed=42)

Author: Mystical Forest Team
Version: 1.0.0
"""

__version__ = "1.0.0"
__author__ = "Mystical Forest Team"

# Check if running inside Blender
try:
    import bpy
    BPY_AVAILABLE = True
except ImportError:
    BPY_AVAILABLE = False

# Only import submodules if bpy is available
if BPY_AVAILABLE:
    from .core.scene_manager import SceneManager, SceneConfig
    from .core.animation import AnimationController
    from .core.materials import MaterialGenerator
    from .core.base_object import BaseProceduralObject, ProceduralUtils
    
    from .generators.tree import TreeGenerator
    from .generators.rock import RockGenerator, CrystalGenerator
    from .generators.mushroom import MushroomGenerator
    from .generators.firefly import FireflyGenerator, FireflySwarm
    from .generators.grass import GrassGenerator
    from .generators.ground import GroundGenerator


def generate_scene(seed: int = None, **kwargs) -> 'SceneManager':
    """
    Quick function to generate a mystical forest scene.
    
    Args:
        seed: Random seed for reproducibility
        **kwargs: Additional configuration parameters
        
    Returns:
        SceneManager instance with generated scene
        
    Example:
        >>> scene = generate_scene(seed=42, tree_count=10)
    """
    if not BPY_AVAILABLE:
        raise RuntimeError("This function must be run inside Blender")
    
    config = SceneConfig()
    
    if seed is not None:
        config.seed = seed
    
    # Apply any additional configuration
    for key, value in kwargs.items():
        if hasattr(config, key):
            setattr(config, key, value)
    
    manager = SceneManager(config)
    manager.generate_full_scene(clear_existing=True)
    
    return manager


def quick_preview(seed: int = 123) -> 'SceneManager':
    """
    Generate a quick preview scene with fewer objects.
    
    Args:
        seed: Random seed
        
    Returns:
        SceneManager instance
    """
    return generate_scene(
        seed=seed,
        tree_count=4,
        rock_count=5,
        mushroom_count=8,
        firefly_count=10,
        grass_patch_count=10,
        crystal_count=3,
        ground_subdivisions=25
    )


__all__ = [
    # Version info
    '__version__',
    '__author__',
    'BPY_AVAILABLE',
    
    # Quick functions
    'generate_scene',
    'quick_preview',
    
    # Core classes
    'SceneManager',
    'SceneConfig', 
    'AnimationController',
    'MaterialGenerator',
    'BaseProceduralObject',
    'ProceduralUtils',
    
    # Generators
    'TreeGenerator',
    'RockGenerator',
    'CrystalGenerator',
    'MushroomGenerator',
    'FireflyGenerator',
    'FireflySwarm',
    'GrassGenerator',
    'GroundGenerator',
]
