"""
Dot Quantity Comparison Task Generator.

Generates two boxes with scattered dots and asks which has more.
"""

import random
import tempfile
import math
from pathlib import Path
from typing import List, Tuple
from PIL import Image, ImageDraw, ImageFont

from core import BaseGenerator, TaskPair, ImageRenderer
from core.video_utils import VideoGenerator
from .config import TaskConfig
from .prompts import get_prompt


class TaskGenerator(BaseGenerator):
    """Dot quantity comparison task generator."""
    
    def __init__(self, config: TaskConfig):
        super().__init__(config)
        self.renderer = ImageRenderer(image_size=config.image_size)
        
        self.video_generator = None
        if config.generate_videos and VideoGenerator.is_available():
            self.video_generator = VideoGenerator(fps=config.video_fps, output_format="mp4")
    
    def generate_task_pair(self, task_id: str) -> TaskPair:
        """Generate one task pair."""
        task_data = self._generate_task_data()
        
        first_image = self._render_initial_state(task_data)
        final_image = self._render_final_state(task_data)
        
        video_path = None
        if self.config.generate_videos and self.video_generator:
            video_path = self._generate_video(first_image, final_image, task_id, task_data)
        
        prompt = get_prompt(task_data.get("type", "default"))
        
        return TaskPair(
            task_id=task_id,
            domain=self.config.domain,
            prompt=prompt,
            first_image=first_image,
            final_image=final_image,
            ground_truth_video=video_path
        )
    
    def _generate_task_data(self) -> dict:
        """Generate dot counts and positions."""
        # Generate two different counts
        count_a = random.randint(self.config.min_dots, self.config.max_dots)
        
        # Ensure different count with minimum difference
        min_count_b = max(self.config.min_dots, count_a - 5)
        max_count_b = min(self.config.max_dots, count_a + 5)
        count_b = random.randint(min_count_b, max_count_b)
        
        # Ensure they're different
        while abs(count_a - count_b) < self.config.min_difference:
            count_b = random.randint(self.config.min_dots, self.config.max_dots)
        
        # Determine winner
        winner = "A" if count_a > count_b else "B"
        
        # Generate random dot positions within boxes
        dots_a = self._generate_dot_positions(count_a)
        dots_b = self._generate_dot_positions(count_b)
        
        return {
            "count_a": count_a,
            "count_b": count_b,
            "dots_a": dots_a,
            "dots_b": dots_b,
            "winner": winner,
            "type": "default",
        }
    
    def _generate_dot_positions(self, count: int) -> List[Tuple[float, float]]:
        """Generate random dot positions (relative 0-1 within box)."""
        positions = []
        margin = 0.15
        max_attempts = 100
        
        for _ in range(count):
            for attempt in range(max_attempts):
                x = random.uniform(margin, 1 - margin)
                y = random.uniform(margin, 1 - margin)
                
                # Check for overlap with existing dots
                overlap = False
                min_dist = 0.12  # Minimum distance between dots
                for px, py in positions:
                    if math.sqrt((x - px) ** 2 + (y - py) ** 2) < min_dist:
                        overlap = True
                        break
                
                if not overlap:
                    positions.append((x, y))
                    break
            else:
                # If max attempts reached, place anyway
                positions.append((random.uniform(margin, 1 - margin), 
                                 random.uniform(margin, 1 - margin)))
        
        return positions
    
    def _draw_box_with_dots(self, draw: ImageDraw.Draw, x: int, y: int, 
                            width: int, height: int, dots: List[Tuple[float, float]],
                            dot_color: tuple, label: str, 
                            highlighted: bool = False, count_label: str = None):
        """Draw a box with scattered dots."""
        # Box background
        if highlighted:
            draw.rectangle([x, y, x + width, y + height], 
                          fill=self.config.highlight_color, 
                          outline=self.config.box_outline, width=3)
        else:
            draw.rectangle([x, y, x + width, y + height], 
                          fill=self.config.box_color, 
                          outline=self.config.box_outline, width=2)
        
        # Draw dots
        radius = self.config.dot_radius
        for dx, dy in dots:
            dot_x = x + int(dx * width)
            dot_y = y + int(dy * height)
            draw.ellipse([dot_x - radius, dot_y - radius, 
                         dot_x + radius, dot_y + radius],
                        fill=dot_color, outline=(0, 0, 0), width=1)
        
        # Draw label
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
        except:
            font = ImageFont.load_default()
        
        draw.text((x + width // 2 - 10, y - 35), label, 
                 fill=(100, 100, 100), font=font)
        
        # Draw count label if provided
        if count_label:
            try:
                count_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
            except:
                count_font = ImageFont.load_default()
            draw.text((x + width // 2 - 15, y + height + 10), count_label, 
                     fill=(100, 100, 100), font=count_font)
    
    def _render_boxes(self, task_data: dict, highlight_winner: bool = False,
                      show_counts: bool = False, counting_progress: int = None) -> Image.Image:
        """Render both boxes with dots."""
        width, height = self.config.image_size
        img = Image.new('RGB', (width, height), self.config.bg_color)
        draw = ImageDraw.Draw(img)
        
        box_width = self.config.box_width
        box_height = self.config.box_height
        gap = 60
        
        total_width = 2 * box_width + gap
        start_x = (width - total_width) // 2
        box_y = (height - box_height) // 2
        
        # Count labels
        count_a = str(task_data["count_a"]) if show_counts else None
        count_b = str(task_data["count_b"]) if show_counts else None
        
        # Box A
        self._draw_box_with_dots(
            draw, start_x, box_y, box_width, box_height,
            task_data["dots_a"], self.config.dot_color_a, "A",
            highlighted=(highlight_winner and task_data["winner"] == "A"),
            count_label=count_a
        )
        
        # Box B
        box_b_x = start_x + box_width + gap
        self._draw_box_with_dots(
            draw, box_b_x, box_y, box_width, box_height,
            task_data["dots_b"], self.config.dot_color_b, "B",
            highlighted=(highlight_winner and task_data["winner"] == "B"),
            count_label=count_b
        )
        
        # Draw counting animation overlay if in progress
        if counting_progress is not None:
            self._draw_counting_overlay(draw, start_x, box_y, box_width, box_height,
                                        task_data, counting_progress, gap)
        
        return img
    
    def _draw_counting_overlay(self, draw: ImageDraw.Draw, start_x: int, box_y: int,
                               box_width: int, box_height: int, task_data: dict,
                               progress: int, gap: int):
        """Draw counting animation overlay with numbers on counted dots."""
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 12)
        except:
            font = ImageFont.load_default()
        
        radius = self.config.dot_radius
        
        # Count dots in box A up to progress
        dots_a = task_data["dots_a"]
        count_a = min(progress, len(dots_a))
        for i in range(count_a):
            dx, dy = dots_a[i]
            dot_x = start_x + int(dx * box_width)
            dot_y = box_y + int(dy * box_height)
            # Draw number
            draw.text((dot_x - 5, dot_y - 8), str(i + 1), fill=(255, 255, 255), font=font)
        
        # Count dots in box B
        dots_b = task_data["dots_b"]
        remaining = progress - len(dots_a)
        if remaining > 0:
            count_b = min(remaining, len(dots_b))
            box_b_x = start_x + box_width + gap
            for i in range(count_b):
                dx, dy = dots_b[i]
                dot_x = box_b_x + int(dx * box_width)
                dot_y = box_y + int(dy * box_height)
                draw.text((dot_x - 5, dot_y - 8), str(i + 1), fill=(255, 255, 255), font=font)
    
    def _render_initial_state(self, task_data: dict) -> Image.Image:
        """Render initial state without highlighting."""
        return self._render_boxes(task_data)
    
    def _render_final_state(self, task_data: dict) -> Image.Image:
        """Render final state with winner highlighted and counts shown."""
        return self._render_boxes(task_data, highlight_winner=True, show_counts=True)
    
    def _generate_video(self, first_image: Image.Image, final_image: Image.Image,
                        task_id: str, task_data: dict) -> str:
        """Generate video showing counting animation."""
        temp_dir = Path(tempfile.gettempdir()) / f"{self.config.domain}_videos"
        temp_dir.mkdir(parents=True, exist_ok=True)
        video_path = temp_dir / f"{task_id}_ground_truth.mp4"
        
        frames = []
        hold_frames = 5
        
        total_dots = task_data["count_a"] + task_data["count_b"]
        
        # Hold initial
        for _ in range(hold_frames):
            frames.append(first_image.copy())
        
        # Counting animation
        for i in range(total_dots + 1):
            frame = self._render_boxes(task_data, counting_progress=i)
            for _ in range(2):  # 2 frames per dot
                frames.append(frame)
        
        # Transition to final
        for i in range(10):
            alpha = i / 9
            frame = Image.blend(frames[-1], final_image, alpha)
            frames.append(frame)
        
        # Hold final
        for _ in range(hold_frames * 2):
            frames.append(final_image.copy())
        
        result = self.video_generator.create_video_from_frames(frames, video_path)
        return str(result) if result else None
