**execution** :  & "C:\Program Files\Blender Foundation\Blender 5.0\blender.exe" --python "d:\Blender project\python_blender_project\main.py"

# Mystical Forest - Procedural 3D Scene Generation

A procedural 3D scene generation system using Blender's Python API (bpy) that creates magical forest environments with animated elements. Fully integrated with VS Code for seamless development and debugging.

![Mystical Forest Preview](docs/preview.png)

## 🌲 Features

### Procedural Generation
- **Trees**: Three styles (Pine, Oak, Willow) with randomized trunk shapes, branching, and foliage
- **Rocks**: Organic-looking rocks with displacement-based geometry and varied materials
- **Mushrooms**: Four cap styles (Dome, Flat, Pointed, Wavy) with multiple color schemes
- **Crystals**: Glowing crystalline formations with refraction effects
- **Grass**: Procedural grass patches with blade variations
- **Fireflies**: Animated glowing particles floating through the scene
- **Ground**: Terrain with procedural height displacement

### Animation
- **Wind Effects**: Trees sway naturally with wind animation
- **Firefly Movement**: Floating path animations with brightness pulsing
- **Glowing Mushrooms**: Pulsating emission for magical mushrooms
- **Camera Animation**: Orbiting camera path around the scene

### Technical Features
- Object-Oriented Design with abstract base classes
- Reproducible generation with seed-based randomization
- Organized scene structure with Blender collections
- Node-based procedural materials
- **VS Code Integration**: Full IntelliSense, debugging, and task automation

## 📁 Project Structure

```
python_blender_project/
├── main.py                 # Main entry point script
├── README.md               # This file
├── blender_runner.py       # Helper script for running in Blender
├── BLENDER_INTEGRATION.md  # VS Code integration guide
├── .vscode/
│   ├── settings.json       # VS Code Python & Blender settings
│   ├── launch.json         # Debug configurations
│   ├── tasks.json          # Build tasks for Blender
│   └── extensions.json     # Recommended extensions
├── config/                 # Configuration directory
│   └── (config files here)
├── core/
│   ├── __init__.py
│   ├── base_object.py      # Abstract base class for generators
│   ├── materials.py        # Procedural material generation
│   ├── scene_manager.py    # Scene orchestration
│   └── animation.py        # Animation controller
└── generators/
    ├── __init__.py
    ├── tree.py             # Tree generator
    ├── rock.py             # Rock and crystal generator
    ├── mushroom.py         # Mushroom generator
    ├── firefly.py          # Firefly generator
    ├── grass.py            # Grass patch generator
    └── ground.py           # Ground/terrain generator
```

## 🚀 How to Run

### Prerequisites
- **Blender 5.0+** (tested on 5.0.1)
- **VS Code** (optional, for development)
- No external dependencies required (uses only bpy and standard library)

### Running the Script

#### Option 1: VS Code Tasks (Fastest)
1. Open the project in VS Code
2. Press `Ctrl+Shift+B` to run the default task
3. Choose one of:
   - **Run in Blender (Full GUI)** - Opens Blender window
   - **Run in Blender (Headless)** - Runs in background
   - **Run main.py in Blender** - Quick execution

#### Option 2: Blender Text Editor
1. Open Blender
2. Switch to the **Scripting** workspace (or open a Text Editor panel)
3. Click **Open** and navigate to `main.py`
4. Click **Run Script** (or press `Alt+P`)

#### Option 3: Command Line
```powershell
# GUI mode (opens Blender window)
& "C:\Program Files\Blender Foundation\Blender 5.0\blender.exe" --python "path\to\main.py"

# Headless mode (no GUI, faster)
& "C:\Program Files\Blender Foundation\Blender 5.0\blender.exe" --background --python "path\to\main.py"
```

### Viewing the Result
1. After running, switch to **Material Preview** or **Rendered** view (press `Z`)
2. Press **Space** to play the animation
3. Use the timeline at the bottom to scrub through frames

## ⚙️ Configuration

### Modifying Parameters

Edit `main.py` to customize the scene:

```python
config = SceneConfig()

# Change seed for different scenes
config.seed = 42

# Adjust object counts
config.tree_count = 8
config.rock_count = 12
config.mushroom_count = 18
config.firefly_count = 25

# Animation settings
config.animation_enabled = True
config.animation_frames = 250
config.wind_strength = 0.12
```

### Using Configuration Files

Save and load configurations:

```python
# Save current config
scene_manager.save_config("config/my_config.json")

# Load from file
from core.scene_manager import SceneConfig
config = SceneConfig.load_from_file("config/my_config.json")
```

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `seed` | int | Random | Random seed for reproducibility |
| `scene_radius` | float | 12.0 | Radius of object distribution |
| `tree_count` | int | 8 | Number of trees to generate |
| `rock_count` | int | 12 | Number of rocks to generate |
| `mushroom_count` | int | 18 | Number of mushrooms |
| `firefly_count` | int | 25 | Number of animated fireflies |
| `grass_patch_count` | int | 30 | Number of grass patches |
| `crystal_count` | int | 6 | Number of glowing crystals |
| `animation_enabled` | bool | True | Enable/disable animations |
| `animation_frames` | int | 250 | Total animation length |
| `wind_strength` | float | 0.12 | Tree wind sway strength |

## 🏗️ Class Architecture

### Core Classes

#### `BaseProceduralObject` (Abstract)
Base class for all procedural generators providing:
- Random seed management
- Transform utilities (position, rotation, scale)
- Collection management
- Material assignment

#### `SceneManager`
Main orchestrator that:
- Coordinates all generators
- Manages scene setup/cleanup
- Handles lighting and camera
- Triggers animations

#### `AnimationController`
Handles all animation:
- Keyframe creation
- Wind effects
- Camera paths
- Emission pulsing

### Generators

| Class | Description |
|-------|-------------|
| `TreeGenerator` | Creates trees with trunk, branches, and foliage |
| `RockGenerator` | Generates organic rock shapes |
| `CrystalGenerator` | Creates glowing crystal formations |
| `MushroomGenerator` | Generates varied mushroom types |
| `FireflyGenerator` | Creates animated glowing fireflies |
| `GrassGenerator` | Generates grass blade patches |
| `GroundGenerator` | Creates terrain with displacement |

### Materials

`MaterialGenerator` creates node-based materials:
- Bark (tree trunks)
- Leaves (foliage)
- Rock (granite, mossy, dark)
- Mushroom caps and stems
- Firefly emission
- Crystal glass
- Ground/dirt

## 🎨 Customization Examples

### Different Forest Styles

**Dense Pine Forest:**
```python
config.tree_count = 15
config.tree_style_weights = {'pine': 0.8, 'oak': 0.15, 'willow': 0.05}
config.tree_min_spacing = 1.5
```

**Mystical Glade:**
```python
config.tree_count = 5
config.mushroom_count = 30
config.firefly_count = 50
config.crystal_count = 12
```

**Rocky Terrain:**
```python
config.rock_count = 25
config.tree_count = 4
config.grass_patch_count = 40
```

### Custom Materials

Modify `core/materials.py` to create new materials:

```python
def create_custom_material(self):
    mat = bpy.data.materials.new(name="CustomMaterial")
    mat.use_nodes = True
    # Add custom nodes...
    return mat
```

## 📊 Performance Tips

- Reduce object counts for faster generation
- Use `quick_preview()` function for testing
- Lower `ground_subdivisions` for simpler terrain
- Disable animations during development with `animation_enabled = False`

## � VS Code Integration

### Setup
- VS Code is pre-configured with Blender Python settings
- All necessary tasks and debug configurations are included
- See `BLENDER_INTEGRATION.md` for detailed setup instructions

### Key Features
- **IntelliSense**: Full code completion for bpy API
- **Debugging**: Set breakpoints and debug scripts with F5
- **Tasks**: Quick task buttons for running in Blender
- **Linting**: Pylint checks while you code

### Recommended Extensions
- `ms-python.python` - Python support
- `ms-python.vscode-pylance` - Advanced IntelliSense
- `blenderfranchise.blender-development` - Blender snippets
- `eamodio.gitlens` - Git integration

## 🔧 Troubleshooting

### "bpy module not available" in VS Code
- This is normal! `bpy` only exists inside Blender, not in VS Code's Python analysis
- Suppressions are already added with `# type: ignore` comments
- The script runs perfectly through Blender

### Script doesn't run
- Ensure you're running it through Blender, not external Python
- Use VS Code tasks: `Ctrl+Shift+B` → "Run in Blender"
- Or command line: `blender --python main.py`

### Scene takes too long to generate
- Reduce object counts in configuration
- Use lower subdivision levels
- Disable grass patches (most performance-intensive)

### Materials appear black
- Switch to Material Preview or Rendered view (press `Z`)
- Ensure lighting is set up properly
- Check that EEVEE or Cycles is selected as render engine

## 📝 License

This project is created for educational purposes as part of an Advanced Python course.

## 👥 Team

Matiullah Abbasi
Farhan
## 🙏 Acknowledgments

- Blender Foundation for the amazing bpy API
- Course instructors for project guidance
