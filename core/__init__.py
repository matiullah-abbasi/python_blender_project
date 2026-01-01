# Core module for the Mystical Forest procedural generation system
# Contains base classes, materials, scene management, and animation utilities

from .base_object import BaseProceduralObject
from .materials import MaterialGenerator
from .scene_manager import SceneManager
from .animation import AnimationController

__all__ = [
    'BaseProceduralObject',
    'MaterialGenerator', 
    'SceneManager',
    'AnimationController'
]
