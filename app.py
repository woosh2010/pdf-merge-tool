import os
import tempfile
import fitz  # PyMuPDF
import streamlit as st

# ========== 配置参数 ==========
TOP_CROP_MM = 29.2
BOTTOM_CROP_MM = 102.1
LEFT_CROP_MM = 0
RIGHT_CROP_MM = 0

A4_WIDTH_PT = 595  # A4 宽度 (points)
A4_HEIGHT_PT = 842  # A4 高度 (points)
MM_TO_PT = 2.834645669


# ============================

def crop_and_merge_to_a4(input_bytes, original_name, output_dpi=300):
    try:
        src_doc = fitz.open(stream=input_bytes, filetype="pdf")
        cropped_pixmaps = []

        # 计算缩放矩阵（提高 DPI）
        zoom = output_dpi / 72.0
        mat = fitz.Matrix(zoom, zoom)

        for page in src_doc:
            rect = page.rect
            new_rect = fitz.Rect(
                LEFT_CROP_MM * MM_TO_PT,
                TOP_CROP_MM * MM_TO_PT,
                rect.width - RIGHT_CROP_MM * MM_TO_PT,
                rect.height - BOTTOM_CROP_MM * MM_TO_PT
            )
            page.set_cropbox(new_rect)
            # 👇 关键：用高 DPI 渲染
            pix = page.get_pixmap(matrix=mat, alpha=False)  # alpha=False 减小体积
            cropped_pixmaps.append(pix)
        src_doc.close()

        out_doc = fitz.open()
        total = len(cropped_pixmaps)

        for i in range(0, total, 2):
            new_page = out_doc.new_page(width=A4_WIDTH_PT, height=A4_HEIGHT_PT)

            pix1 = cropped_pixmaps[i]
            if pix1:
                # 注意：现在 pixmap 分辨率更高，但 insert_image 仍按 A4_WIDTH_PT 缩放
                new_page.insert_image(
                    fitz.Rect(0, 0, A4_WIDTH_PT, A4_HEIGHT_PT // 2),
                    pixmap=pix1
                )

            if i + 1 < total:
                pix2 = cropped_pixmaps[i + 1]
                if pix2:
                    new_page.insert_image(
                        fitz.Rect(0, A4_HEIGHT_PT // 2, A4_WIDTH_PT, A4_HEIGHT_PT),
                        pixmap=pix2
                    )

        output_bytes = out_doc.tobytes()
        out_doc.close()

        base_name = os.path.splitext(original_name)[0]
        output_name = f"{base_name}_合app.pyapp.py并裁剪.pdf"
        return output_bytes, output_name

    except Exception as e:
        return None, str(e)


# ========== Streamlit 界面 ==========
st.set_page_config(page_title="PDF 合并裁剪工具", layout="centered")
st.title("📄 PDF 合并裁剪工具")
st.markdown("将每两页裁剪后上下拼接为一张 A4")

uploaded_file = st.file_uploader("选择一个 PDF 文件", type=["pdf"])

if uploaded_file is not None:
    st.info(f"已选择文件：{uploaded_file.name}")

    if st.button("🚀 开始处理"):
        with st.spinner("正在处理中，请稍候..."):
            input_bytes = uploaded_file.read()
            result_bytes, output_name = crop_and_merge_to_a4(input_bytes, uploaded_file.name)

        if result_bytes:
            st.success("✅ 处理完成！")
            st.download_button(
                label="📥 下载结果文件",
                data=result_bytes,
                file_name=output_name,
                mime="application/pdf"
            )
        else:
            st.error(f"❌ 处理失败：{output_name}")

st.markdown("---")
st.caption("💡 说明：自动裁剪上边 29.2mm、下边 102.1mm，并将每两页合并到一张 A4。")