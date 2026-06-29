import os
from PIL import Image, ImageDraw, ImageFont

def make_assets():
    # Create assets dir
    os.makedirs("assets", exist_ok=True)
    
    # 1. Create cover_page_banner.png (1920x1080)
    img_banner = Image.new("RGB", (1920, 1080), color=(10, 15, 30))  # Dark Navy
    draw = ImageDraw.Draw(img_banner)
    
    # Draw background grid & particles
    for i in range(0, 1920, 80):
        draw.line([(i, 0), (i, 1080)], fill=(20, 30, 50), width=1)
    for i in range(0, 1080, 80):
        draw.line([(0, i), (1920, i)], fill=(20, 30, 50), width=1)
        
    # Draw some abstract glowing shapes on the right side
    draw.ellipse([1200, 200, 1700, 700], outline=(150, 50, 250), width=4) # Purple circle
    draw.ellipse([1300, 300, 1600, 600], outline=(0, 200, 150), width=6)  # Teal circle
    
    font_title = None
    font_subtitle = None
    font_body = None
    try:
        font_path = "C:\\Windows\\Fonts\\arial.ttf"
        font_title = ImageFont.truetype(font_path, 96)
        font_subtitle = ImageFont.truetype(font_path, 48)
        font_body = ImageFont.truetype(font_path, 32)
    except Exception:
        font_title = ImageFont.load_default()
        font_subtitle = ImageFont.load_default()
        font_body = ImageFont.load_default()
        
    # Draw Project Title & Tagline
    draw.text((150, 350), "TRAVEL-COMPANION", fill=(255, 255, 255), font=font_title)
    draw.text((150, 480), "Automated | Secure | Intelligent", fill=(0, 200, 150), font=font_subtitle)
    
    # Draw 3 key features at the bottom
    draw.text((150, 700), "• ADK Multi-Agent Orchestration", fill=(200, 200, 250), font=font_body)
    draw.text((150, 760), "• Local MCP Server Integration", fill=(200, 200, 250), font=font_body)
    draw.text((150, 820), "• Safety & PII Redaction Checkpoint", fill=(200, 200, 250), font=font_body)
    
    # Save cover page banner
    img_banner.save("assets/cover_page_banner.png")
    
    # 2. Create architecture_diagram.png (1920x1080)
    img_diag = Image.new("RGB", (1920, 1080), color=(10, 15, 30))
    draw_d = ImageDraw.Draw(img_diag)
    
    # Draw background grid
    for i in range(0, 1920, 80):
        draw_d.line([(i, 0), (i, 1080)], fill=(20, 30, 50), width=1)
    for i in range(0, 1080, 80):
        draw_d.line([(0, i), (1920, i)], fill=(20, 30, 50), width=1)
        
    # Draw Title
    draw_d.text((100, 80), "TravelCompanion — Agent Workflow", fill=(255, 255, 255), font=font_subtitle)
    
    # Let's draw nodes as glassmorphism-style cards
    def draw_node(x1, y1, x2, y2, title, subtitle, border_color):
        draw_d.rectangle([x1, y1, x2, y2], fill=(15, 25, 45), outline=border_color, width=3)
        if font_body:
            draw_d.text((x1 + 20, y1 + 30), title, fill=(255, 255, 255), font=font_body)
            try:
                font_small = ImageFont.truetype("C:\\Windows\\Fonts\\arial.ttf", 20)
                draw_d.text((x1 + 20, y1 + 80), subtitle, fill=(150, 170, 200), font=font_small)
            except Exception:
                draw_d.text((x1 + 20, y1 + 80), subtitle, fill=(150, 170, 200), font=font_body)
                
    draw_node(100, 480, 260, 620, "START", "User Request", (0, 200, 255))
    draw_node(340, 480, 660, 620, "Security Checkpoint", "PII & Injection Check", (255, 120, 0)) # Orange
    draw_node(740, 480, 1060, 620, "Orchestrator Node", "Delegates Sub-Tasks", (0, 255, 150)) # Green/Teal
    draw_node(740, 740, 1060, 880, "Security Failure", "Blocks Unsafe Input", (255, 0, 50)) # Red
    draw_node(1140, 480, 1460, 620, "Human Review ✋", "HITL (RequestInput)", (0, 150, 255)) # Blue
    draw_node(1540, 480, 1820, 620, "Final Output", "Formats Proposal", (0, 255, 100)) # Green
    
    # MCP Server Panel
    draw_d.rectangle([740, 150, 1060, 380], fill=(25, 35, 60), outline=(200, 50, 250), width=4)
    draw_d.text((760, 170), "MCP Server Tools", fill=(255, 255, 255), font=font_body)
    try:
        font_s = ImageFont.truetype("C:\\Windows\\Fonts\\arial.ttf", 20)
        draw_d.text((760, 220), "• get_weather_forecast\n• search_flights_hotels\n• get_local_events", fill=(200, 200, 250), font=font_s)
    except Exception:
        draw_d.text((760, 220), "• Weather & Accommodation", fill=(200, 200, 250), font=font_body)

    # Draw connecting arrows and labels
    def draw_arrow(start_pt, end_pt, label=""):
        draw_d.line([start_pt, end_pt], fill=(100, 120, 150), width=3)
        if end_pt[0] > start_pt[0]:
            draw_d.polygon([end_pt, (end_pt[0]-15, end_pt[1]-10), (end_pt[0]-15, end_pt[1]+10)], fill=(100, 120, 150))
        elif end_pt[1] > start_pt[1]:
            draw_d.polygon([end_pt, (end_pt[0]-10, end_pt[1]-15), (end_pt[0]+10, end_pt[1]-15)], fill=(100, 120, 150))
        if label and font_body:
            try:
                font_lbl = ImageFont.truetype("C:\\Windows\\Fonts\\arial.ttf", 18)
                draw_d.text(( (start_pt[0]+end_pt[0])/2 - 30, (start_pt[1]+end_pt[1])/2 - 25 ), label, fill=(200, 200, 200), font=font_lbl)
            except Exception:
                draw_d.text(( (start_pt[0]+end_pt[0])/2 - 30, (start_pt[1]+end_pt[1])/2 - 25 ), label, fill=(200, 200, 200), font=font_body)

    draw_arrow((260, 550), (340, 550))
    draw_arrow((660, 550), (740, 550), "SAFE")
    
    draw_d.line([(500, 620), (500, 810), (740, 810)], fill=(100, 120, 150), width=3)
    draw_d.polygon([(740, 810), (725, 800), (725, 820)], fill=(100, 120, 150))
    try:
        font_lbl = ImageFont.truetype("C:\\Windows\\Fonts\\arial.ttf", 18)
        draw_d.text((510, 780), "SECURITY_EVENT", fill=(255, 80, 80), font=font_lbl)
    except Exception:
        draw_d.text((510, 780), "BLOCKED", fill=(255, 80, 80), font=font_body)

    draw_arrow((1060, 550), (1140, 550))
    draw_arrow((1460, 550), (1540, 550), "APPROVED")
    
    draw_d.line([(1060, 810), (1680, 810), (1680, 620)], fill=(100, 120, 150), width=3)
    draw_d.polygon([(1680, 620), (1670, 635), (1690, 635)], fill=(100, 120, 150))
    
    draw_d.line([(900, 380), (900, 480)], fill=(150, 50, 250), width=2)
    draw_d.polygon([(900, 380), (890, 395), (910, 395)], fill=(150, 50, 250))
    draw_d.polygon([(900, 480), (890, 465), (910, 465)], fill=(150, 50, 250))
    
    img_diag.save("assets/architecture_diagram.png")
    print("Assets generated successfully!")

if __name__ == "__main__":
    make_assets()
