from src.financial_agent.graph import create_graph
import os

def generate_image():
    print("Generating graph...")
    graph = create_graph()
    try:
        # Generate the image
        print("Drawing mermaid png...")
        png_data = graph.get_graph().draw_mermaid_png()
        
        # Save to file
        output_file = "financial_agent_graph.png"
        with open(output_file, "wb") as f:
            f.write(png_data)
        print(f"Graph image saved to {os.path.abspath(output_file)}")
    except Exception as e:
        print(f"Error generating graph image: {e}")
        # Fallback to mermaid code if image generation fails (sometimes happens without proper backend)
        try:
             mer_code = graph.get_graph().draw_mermaid()
             print("\nMermaid Code (in case PNG generation failed):")
             print(mer_code)
        except Exception as inner_e:
             print(f"Could not even generate mermaid code: {inner_e}")

if __name__ == "__main__":
    generate_image()
