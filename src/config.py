"""
Dot Quantity Comparison Task Configuration.
"""

from pydantic import Field
from core import GenerationConfig


class TaskConfig(GenerationConfig):
    """
    Dot Quantity Comparison task configuration.
    
    Task: Given two boxes with scattered dots, determine which box
    contains more dots.
    """
    
    domain: str = Field(default="dot_comparison")
    image_size: tuple[int, int] = Field(default=(512, 512))
    
    generate_videos: bool = Field(default=True)
    video_fps: int = Field(default=10)
    
    # Dot settings
    min_dots: int = Field(default=5, description="Minimum dots in smaller group")
    max_dots: int = Field(default=20, description="Maximum dots in larger group")
    min_difference: int = Field(default=1, description="Minimum difference between groups")
    dot_radius: int = Field(default=12, description="Radius of each dot")
    
    # Box settings
    box_width: int = Field(default=180, description="Width of each box")
    box_height: int = Field(default=200, description="Height of each box")
    
    # Colors
    bg_color: tuple[int, int, int] = Field(default=(255, 255, 255))
    box_color: tuple[int, int, int] = Field(default=(240, 240, 240))
    box_outline: tuple[int, int, int] = Field(default=(100, 100, 100))
    dot_color_a: tuple[int, int, int] = Field(default=(50, 100, 200))
    dot_color_b: tuple[int, int, int] = Field(default=(200, 100, 50))
    highlight_color: tuple[int, int, int] = Field(default=(50, 200, 50))
