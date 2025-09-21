from colorama import Fore, Style
import time
from typing import Optional

display_thinking_frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
display_frame_index = 0

def display_agent_message(message: str):
    """Display agent's message in cyan color on the left side with bright style"""
    print(f"{Fore.CYAN}Jarvis: {message}{Style.RESET_ALL}")
    
def display_user_message(message: str):
    """Display user's message in blue color on the right side with normal style"""
    print(f"{Fore.BLUE}User: {message}{Style.RESET_ALL}")
    
def display_thinking(message: Optional[str] = "Thinking"):
    """Display a thinking animation with optional message in dim style"""
    global display_frame_index
    frame = display_thinking_frames[display_frame_index]
    dots = '.'*display_frame_index
    display_frame_index = (display_frame_index + 1) % len(display_thinking_frames)
    print(f"\r{Style.DIM}{Fore.YELLOW}{frame} Agent: {message}{dots}{Style.RESET_ALL}", end="")
    time.sleep(0.2)
    
def clear_thinking():
    """Clear the thinking animation line"""
    print("\r" + " " * 50 + "\r", end="")

def display_error(message: str):
    """Display error message in red with bright style"""
    print(f"{Fore.RED}Error: {message}{Style.RESET_ALL}")

def display_system_message(message: str):
    """Display system message in magenta with bright style"""
    print(f"{Fore.MAGENTA}System: {message}{Style.RESET_ALL}")

def display_separator():
    """Display a separator line"""
    print(f"{Style.DIM}{Fore.BLUE}{'-' * 80}{Style.RESET_ALL}\n")
