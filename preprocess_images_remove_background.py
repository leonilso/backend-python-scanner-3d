from rembg import remove
from PIL import Image

def preprocess_images_remove_background(SOURCE_IMAGES_DIR, IMAGES_CLEAN_DIR):
    print("\n[0/8] Removendo fundos das imagens com IA...")
    IMAGES_CLEAN_DIR.mkdir(exist_ok=True)
    
    for img_path in SOURCE_IMAGES_DIR.glob('*.*'):
        if img_path.suffix.lower() in ['.jpg', '.jpeg', '.png']:
            output_path = IMAGES_CLEAN_DIR / f"{img_path.stem}.png"
            
            if not output_path.exists():
                input_image = Image.open(img_path)
                # Remove o fundo e salva com canal Alpha (fundo transparente)
                output_image = remove(input_image)
                
                # Para evitar problemas com o COLMAP, criamos um fundo branco puro ou preto puro
                bg = Image.new("RGBA", output_image.size, (50, 205, 50, 255))
                final_image = Image.alpha_composite(bg, output_image).convert("RGB")
                
                final_image.save(output_path)
                print(f"Limpa: {output_path.name}")