import os
import sys
import argparse
from pdf2image import convert_from_path
from PIL import Image
import numpy as np

def change_black_to_blue(image):
    # 将图像转换为 RGBA
    img = image.convert("RGBA")
    data = np.array(img)

    # 获取 R, G, B, A 通道
    r, g, b, a = data[:,:,0], data[:,:,1], data[:,:,2], data[:,:,3]

    # 定义“黑色”或“深灰色”的阈值
    # 乐谱通常是白底黑字，黑色部分的 RGB 值都很低
    threshold = 150 
    
    # 找到所有 RGB 值都小于阈值的像素（即黑色/深灰色部分）
    black_areas = (r < threshold) & (g < threshold) & (b < threshold)

    # 将这些区域改为蓝色 (0, 0, 255)
    # 或者深蓝色 (0, 0, 139) 以保证打印清晰
    data[black_areas, 0] = 0   # R
    data[black_areas, 1] = 0   # G
    data[black_areas, 2] = 139 # B (DarkBlue)

    return Image.fromarray(data).convert("RGB")

def process_pdf(input_path, output_path):
    print(f"正在处理: {input_path}")
    # 将 PDF 转换为图像列表
    print("正在将 PDF 转换为图像...")
    pages = convert_from_path(input_path, dpi=150)
    
    processed_pages = []
    for i, page in enumerate(pages):
        print(f"正在处理第 {i+1} 页...")
        new_page = change_black_to_blue(page)
        processed_pages.append(new_page)
    
    # 将处理后的图像保存回 PDF
    if processed_pages:
        print("正在保存 PDF...")
        processed_pages[0].save(
            output_path, 
            save_all=True, 
            append_images=processed_pages[1:], 
            resolution=150.0, 
            quality=85
        )
        print(f"成功保存到: {output_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Convert PDF black text to blue for better printing.')
    parser.add_argument('input_pdf', type=str, help='Path to the input PDF file')
    parser.add_argument('-o', '--output', type=str, default=None, 
                        help='Path to the output PDF file (default: input_name_blueprint.pdf)')
    
    args = parser.parse_args()
    
    input_pdf = args.input_pdf
    
    # Check if input file exists
    if not os.path.exists(input_pdf):
        print(f"Error: Input file '{input_pdf}' not found!")
        sys.exit(1)
    
    # Generate output path if not provided
    if args.output:
        output_pdf = args.output
    else:
        # Extract directory, filename, and extension
        dir_name = os.path.dirname(input_pdf)
        base_name = os.path.basename(input_pdf)
        name, ext = os.path.splitext(base_name)
        
        # Add _blueprint suffix
        output_pdf = os.path.join(dir_name, f"{name}_blueprint{ext}")
    
    process_pdf(input_pdf, output_pdf)
