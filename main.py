"""
main.py - Main Entry Point for Mystical Forest Scene Generation

This is the main script to run inside Blender to generate the procedural
mystical forest scene. Run this script through Blender's Text Editor or
via the command line with Blender's Python interpreter.

Usage:
    1. Open Blender
    2. Go to Scripting workspace
    3. Open this file in the Text Editor
    4. Click "Run Script" or press Alt+P
    
    OR run from command line:
    blender --python main.py

Author: Mystical Forest Team
"""

import sys
import os

# Add project root to path for imports
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Check if running inside Blender
try:
    import bpy
    INSIDE_BLENDER = True
except ImportError:
    INSIDE_BLENDER = False
    print("=" * 50)
    print("ERROR: This script must be run inside Blender!")
    print("=" * 50)
    print("\nTo run this script:")
    print("1. Open Blender")
    print("2. Go to the Scripting workspace")
    print("3. Open this file in the Text Editor")
    print("4. Click 'Run Script' or press Alt+P")
    print("\nAlternatively, run from command line:")
    print("  blender --python main.py")
    print("=" * 50)


def main():
    """
    Main function to generate the mystical forest scene.
    
    This function:
    1. Creates a scene configuration
    2. Initializes the scene manager
    3. Generates all procedural elements
    4. Sets up animations and camera
    """
    if not INSIDE_BLENDER:
        return
    
    # Import scene manager
    from core.scene_manager import SceneManager, SceneConfig
    
    # ========================================
    # CONFIGURATION - Modify these values!
    # ========================================
    
    # Create configuration (or load from file)
    config = SceneConfig()
    
    # Set random seed (change for different scenes)
    # Use None for random seed each time
    config.seed = 42  # Change this for different results!
    
    # Scene size
    config.scene_radius = 12.0
    config.ground_size = 30.0
    
    # Object counts - adjust for performance/density
    config.tree_count = 8           # Number of trees (5-15 recommended)
    config.rock_count = 12          # Number of rocks (8-20 recommended)  
    config.mushroom_count = 18      # Number of mushrooms (10-25 recommended)
    config.firefly_count = 25       # Number of fireflies (15-40 recommended)
    config.grass_patch_count = 30   # Number of grass patches (20-50 recommended)
    config.crystal_count = 6        # Number of crystals (3-10 recommended)
    
    # Tree distribution
    config.tree_min_spacing = 2.5
    config.tree_style_weights = {
        'pine': 0.35,   # Conical pine trees
        'oak': 0.45,    # Round oak trees
        'willow': 0.20  # Drooping willow trees
    }
    
    # Animation settings
    config.animation_enabled = True
    config.animation_frames = 250   # Total animation length
    config.animation_fps = 24
    config.wind_strength = 0.12     # Wind effect on trees
    
    # Lighting atmosphere
    config.ambient_color = (0.08, 0.12, 0.18)  # Dark blue ambient
    config.sun_strength = 1.8
    
    # ========================================
    # SCENE GENERATION
    # ========================================
    
    # Create scene manager with configuration
    scene_manager = SceneManager(config)
    
    # Generate the complete scene
    scene_manager.generate_full_scene(clear_existing=True)
    
    # Print scene statistics
    stats = scene_manager.get_scene_stats()
    print("\n" + "=" * 50)
    print("SCENE STATISTICS")
    print("=" * 50)
    for key, value in stats.items():
        print(f"  {key}: {value}")
    print("=" * 50)
    
    # ========================================
    # OPTIONAL: Save scene and config
    # ========================================
    
    # Uncomment these lines to save the scene:
    # scene_manager.save_scene(os.path.join(project_root, "mystical_forest.blend"))
    # scene_manager.save_config(os.path.join(project_root, "config", "scene_config.json"))
    
    print("\n✨ Mystical Forest scene generated successfully!")
    print("Press Space to play animation, or use timeline controls.")
    print("Switch to 'Rendered' view (Z key) for best visuals.")


def generate_with_custom_config(config_path: str):
    """
    Generate scene from a saved configuration file.
    
    Args:
        config_path: Path to JSON configuration file
    """
    if not INSIDE_BLENDER:
        return
    
    from core.scene_manager import SceneManager, SceneConfig
    
    # Load configuration from file
    config = SceneConfig.load_from_file(config_path)
    
    # Generate scene
    scene_manager = SceneManager(config)
    scene_manager.generate_full_scene(clear_existing=True)


def quick_preview():
    """
    Generate a quick preview scene with fewer objects.
    
    Useful for testing and iteration.
    """
    if not INSIDE_BLENDER:
        return
    
    from core.scene_manager import SceneManager, SceneConfig
    
    config = SceneConfig()
    config.seed = 123
    
    # Reduced counts for faster generation
    config.tree_count = 4
    config.rock_count = 5
    config.mushroom_count = 8
    config.firefly_count = 10
    config.grass_patch_count = 10
    config.crystal_count = 3
    
    # Simplified ground
    config.ground_subdivisions = 25
    
    scene_manager = SceneManager(config)
    scene_manager.generate_full_scene(clear_existing=True)
    
    print("\n🔍 Quick preview generated!")


# ========================================
# RUN THE SCRIPT
# ========================================

if __name__ == "__main__" or INSIDE_BLENDER:
    # Choose which function to run:
    
    # Option 1: Full scene (default)
    main()
    
    # Option 2: Quick preview (uncomment to use)
    # quick_preview()
    
    # Option 3: Load from config file (uncomment and set path)
    # generate_with_custom_config("config/scene_config.json")
