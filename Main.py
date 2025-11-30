import pandas as pd
import matplotlib.pyplot as plt

# Data link
file_path = "Data/data_ShopKPlus.xlsx"

# Function
def printf(title, df):
    print(f"{title}\n")
    print(df)
    print(">>>>------------------------------------<<<<\n")

def check_null(name, df):
    df_null = df[df.isnull().any(axis=1)]
    if not df_null.empty:
        title = "Lỗi NULL trong bảng " + name
        printf(title, df_null)
    else:
        print(f">>> Không có lỗi NULL trong bảng {name}\n")


def check_duplicate(name, df):
    df_dup = df[df.duplicated()]
    if not df_dup.empty:
        title = "Dữ liệu TRÙNG trong bảng " + name
        printf(title, df_dup)
    else:
        print(f">>> Không có dữ liệu TRÙNG trong bảng {name}\n")

#Main
#--------------------------------------Request 1---------------------------------------------#
# 1 Đọc file 
df_cuahang = pd.read_excel(file_path, sheet_name="CuaHang")
df_hanghoa = pd.read_excel(file_path, sheet_name="HangHoa")
df_giaodich = pd.read_excel(file_path, sheet_name="GiaoDich")

# 2 Chuẩn hóa tên tỉnh thành
df_cuahang["TinhThanh"] = (
    df_cuahang["TinhThanh"]
    .astype("string")
    .str.strip()                            # bỏ khoảng trắng đầu & cuối
    .str.replace(r"\s+", " ", regex=True)   # thay nhiều khoảng trắng bằng 1 khoảng trắng
    .str.title()                            # viết hoa chữ cái đầu
)

df_cuahang["QuanHuyen"] = (
    df_cuahang["QuanHuyen"]
    .astype("string")
    .str.strip()                            # bỏ khoảng trắng đầu & cuối
    .str.replace(r"\s+", " ", regex=True)   # thay nhiều khoảng trắng bằng 1 khoảng trắng
    .str.title()                            # viết hoa chữ cái đầu
)

# 3.1 Kiểm tra giá trị Null và giá trị trùng lặp
check_null("Cửa Hàng", df_cuahang)
check_duplicate("Cửa Hàng", df_cuahang)

check_null("Hàng Hóa", df_hanghoa)
check_duplicate("Hàng Hóa", df_hanghoa)

check_null("Giao Dịch", df_giaodich)
check_duplicate("Giao Dịch", df_giaodich)

# 4 Chuyển kiểu dữ liệu
df_giaodich["Ngay"] = pd.to_datetime(df_giaodich["Ngay"])       #Chuẩn hóa kiểu dữ liệu ngày
df_hanghoa["GiaBan"] = df_hanghoa["GiaBan"].astype("int")       #Chuẩn hóa kiểu dữ liệu số (int)
df_giaodich["SoLuong"] = df_giaodich["SoLuong"].astype("int")

#--------------------------------------Request 2---------------------------------------------#
# Merge Data
df_all = pd.merge(df_giaodich,df_hanghoa,how='inner',on="MaHang")
df_all = pd.merge(df_all,df_cuahang,how='inner',on="MaCuaHang")

#--------------------------------------Request 3---------------------------------------------#
# 1 Add Colum
df_all["DoanhThu"]=df_all["SoLuong"]*df_all["GiaBan"]
df_all["Thang"]=df_all["Ngay"].dt.month

# 2 Phân tích tổng quan
## Tổng Doanh thu toàn hệ thống
tong_doanh_thu = df_all["DoanhThu"].sum()
print("\n>>>>---------Báo cáo tổng thể doanh thu---------<<<<")
print("\n Tổng doanh thu:", f"{tong_doanh_thu:,}")
## Tổng doanh thu theo cửa hàng
df_doanhthu_cuahang = df_all.groupby(["MaCuaHang","TenCuaHang"])["DoanhThu"].sum().reset_index()
printf("Tổng doanh thu theo cửa hàng", df_doanhthu_cuahang)

## Tổng doanh thu theo tỉnh thành
df_doanhthu_tinhthanh = df_all.groupby("TinhThanh")["DoanhThu"].sum().reset_index()
printf("Tổng doanh thu theo tỉnh thành", df_doanhthu_tinhthanh)

## Tổng doanh thu theo mục sản phẩm
df_doanhthu_mucsanpham = df_all.groupby("DanhMuc")["DoanhThu"].sum().reset_index()
printf("Tổng doanh thu theo mục sản phẩm", df_doanhthu_mucsanpham)

# 3 Sản phẩm và cửa hàng
## Top 10 sản phẩm bán chạy nhất
top10_sanpham_banchay = df_all.groupby(["MaHang", "TenHang"])["SoLuong"].sum().nlargest(10).reset_index()
printf("Top 10 sản phẩm bán chạy nhất", top10_sanpham_banchay)

## Top 10 sản phẩm có danh thu cao nhất
top10_sanpham_doanhthucao = df_all.groupby(["MaHang", "TenHang"])["DoanhThu"].sum().nlargest(10).reset_index()
printf("Top 10 sản phẩm doanh thu cao nhất", top10_sanpham_doanhthucao)

## Top 5 cửa hàng có doanh thu cao nhất
top5_cuahang_doanhthucao = df_all.groupby(["MaCuaHang", "TenCuaHang"])["DoanhThu"].sum().nlargest(5).reset_index()
printf("Top 5 cửa hàng có doanh thu cao nhất", top5_cuahang_doanhthucao)

## Top 5 cửa hàng có lượng bán thấp nhất
top5_cuahang_luongbanthap = df_all.groupby(["MaCuaHang", "TenCuaHang"])["SoLuong"].sum().nsmallest(5).reset_index()
printf("Top 5 cửa hàng có lượng bán thấp nhất", top5_cuahang_luongbanthap)

# 4 Phân tích theo vị trí cửa hàng
## Vị trí có danh thu trung bình cao nhất, đổi tên cột tránh nhầm lẫn
dt_dthu_tb_vitri = df_all.groupby("ViTri")["DoanhThu"].mean().reset_index().rename(columns={"DoanhThu": "DoanhThuTB"})
vitri_dthu_tb_cao_nhat = dt_dthu_tb_vitri.nlargest(1, "DoanhThuTB").reset_index(drop=True)
printf("Vị trí có doanh thu trung bình cao nhất", vitri_dthu_tb_cao_nhat)

## Vị trí có số giao dịch nhiều nhất
vitri_gd_nhieu_nhat = df_all.groupby("ViTri").size().reset_index(name="SoGiaoDich").nlargest(1, "SoGiaoDich").reset_index(drop=True)
printf("Vị trí có số giao dịch nhiều nhất", vitri_gd_nhieu_nhat)

#--------------------------------------Request 4---------------------------------------------#
# 1 Phân tích xu hướng danh thu từng tháng
dt_dthu_thang = df_all.groupby("Thang")["DoanhThu"].sum().sort_index().reset_index()
printf("Doanh thu từng tháng", dt_dthu_thang)

# 2 Top 5 sản phẩm bán chạy theo từng thành phố
top5_sp_theo_tinh = (
    df_all.groupby(["TinhThanh", "MaHang", "TenHang"])["SoLuong"]
    .sum()
    .reset_index()
    .sort_values(["TinhThanh", "SoLuong"], ascending=[True, False])
    .groupby("TinhThanh")
    .head(5).reset_index(drop=True)
)
printf("Top 5 sản phẩm bán chạy theo từng thành phố", top5_sp_theo_tinh)

# 3 Top 3 nhà cung cấp mà lại doanh thu cao nhất
top3_ncc = df_all.groupby("NhaCungCap")["DoanhThu"].sum().reset_index().nlargest(3, "DoanhThu").reset_index(drop=True)
printf("Top 3 nhà cung cấp mang lại doanh thu cao nhất", top3_ncc)

# 4 Top 5 sản phẩm có lượng bán thấp nhất
top5_sp_thapnhat = df_all.groupby("TenHang")["SoLuong"].sum().reset_index().nsmallest(5, "SoLuong").reset_index(drop=True)
printf("Top 5 sản phẩm có lượng bán thấp nhất", top5_sp_thapnhat)

# 5 Vẽ biểu đồ trực quan
## Doanh thu theo tháng (Line chart)
plt.figure(num="Biểu đồ doanh thu theo tháng", figsize=(14, 8))
plt.plot(dt_dthu_thang["Thang"],dt_dthu_thang["DoanhThu"],marker="o",linewidth=2)
plt.title("Doanh thu theo tháng", fontsize=16)
plt.xlabel("Tháng", fontsize=12)
plt.ylabel("Doanh thu", fontsize=12)
plt.xticks(dt_dthu_thang["Thang"])
plt.tight_layout()
plt.show()

## Top 10 mặt hàng có doanh thu cao nhất (Bar chart)
plt.figure(num="Top 10 mặt hàng có doanh thu cao nhất",figsize=(14, 8))
plt.bar(top10_sanpham_doanhthucao["TenHang"], top10_sanpham_doanhthucao["DoanhThu"])
plt.title("Top 10 mặt hàng có doanh thu cao nhất", fontsize=16)
plt.xlabel("Tên hàng")
plt.ylabel("Doanh thu")
for i, v in enumerate(top10_sanpham_doanhthucao["DoanhThu"]):
    plt.text(i, v, f"{v:,.0f}", ha='center', va='bottom')
plt.xticks(rotation=45)
plt.grid(axis='y', linestyle="--", alpha=0.5)
plt.tight_layout()
plt.show()

## So sánh doanh thu TB của các loại vị trí cửa hàng
plt.figure(num="So sánh doanh thu trung bình theo loại vị trí",figsize=(14, 8))
plt.bar(dt_dthu_tb_vitri["ViTri"], dt_dthu_tb_vitri["DoanhThuTB"])
plt.title("So sánh doanh thu TB theo loại vị trí", fontsize=16)
plt.xlabel("Loại vị trí")
plt.ylabel("Doanh thu trung bình")
for i, v in enumerate(dt_dthu_tb_vitri["DoanhThuTB"]):
    plt.text(i, v, f"{v:,.0f}", ha='center', va='bottom')
plt.xticks(rotation=45)
plt.grid(axis='y', linestyle="--", alpha=0.5)
plt.ylim(1000, 1200)
plt.tight_layout()
plt.show()

#End
#>>>>>>>>>>>>>>>>Thanks for checking!<<<<<<<<<<<<<<<<<<<<<<<#
