﻿-- Tạo CSDL
CREATE DATABASE QLDT

-- Sử dụng CSDL
USE QLDT



CREATE TABLE SINHVIEN(
	MSSV CHAR(8) PRIMARY KEY,
	TENSV NVARCHAR(30) NOT NULL,
	SODT VARCHAR(10),
	LOP CHAR(10) NOT NULL,
	DIACHI NCHAR(50) NOT NULL
)

-- Bảng DETAI
CREATE TABLE DETAI(
	MSDT CHAR(6) PRIMARY KEY,
	TENDT NVARCHAR(30) NOT NULL
)

-- Bảng HOCVI
CREATE TABLE HOCVI(
	MSHV INT PRIMARY KEY, 
	TENHV NVARCHAR(20) NOT NULL
)

-- Bảng HOCHAM
CREATE TABLE HOCHAM(
	MSHH INT PRIMARY KEY, 
	TENHH NVARCHAR(20) NOT NULL
)

-- Bảng SV_DETAI
CREATE TABLE SV_DETAI(
	MSSV CHAR(8) FOREIGN KEY REFERENCES SINHVIEN(MSSV), 
	MSDT CHAR(6) FOREIGN KEY REFERENCES DETAI(MSDT),
	PRIMARY KEY(MSSV, MSDT)
)

-- Bảng GIAOVIEN
CREATE TABLE GIAOVIEN(
	MSGV CHAR(5) PRIMARY KEY, 
	TENGV NVARCHAR(30) NOT NULL, 
	DIACHI NVARCHAR(50) NOT NULL, 
	SODT VARCHAR(10) NOT NULL, 
	MSHH INT FOREIGN KEY REFERENCES HOCHAM(MSHH), 
	NAMHH SMALLDATETIME NOT NULL
)

-- Bảng CHUYENNGANH
CREATE TABLE CHUYENNGANH(
	MSCN INT PRIMARY KEY, 
	TENCN NVARCHAR(30) NOT NULL
)

-- Bảng GV_HV_CN
CREATE TABLE GV_HV_CN(
	MSGV CHAR(5) FOREIGN KEY REFERENCES GIAOVIEN(MSGV), 
	MSHV INT FOREIGN KEY REFERENCES HOCVI(MSHV), 
	MSCN INT FOREIGN KEY REFERENCES CHUYENNGANH(MSCN), 
	NAM SMALLDATETIME NOT NULL,
	PRIMARY KEY(MSGV, MSHV, MSCN)
)

-- Bảng GV_HDDT
CREATE TABLE GV_HDDT(
	MSGV CHAR(5) FOREIGN KEY REFERENCES GIAOVIEN(MSGV), 
	MSDT CHAR(6) FOREIGN KEY REFERENCES DETAI(MSDT), 
	DIEM FLOAT NOT NULL,
	PRIMARY KEY(MSGV, MSDT)
)

-- Bảng GV_PBDT
CREATE TABLE GV_PBDT(
	MSGV CHAR(5) FOREIGN KEY REFERENCES GIAOVIEN(MSGV), 
	MSDT CHAR(6) FOREIGN KEY REFERENCES DETAI(MSDT), 
	DIEM FLOAT NOT NULL,
	PRIMARY KEY(MSGV, MSDT)
)

-- Bảng GV_UVDT
CREATE TABLE GV_UVDT(
	MSGV CHAR(5) FOREIGN KEY REFERENCES GIAOVIEN(MSGV), 
	MSDT CHAR(6) FOREIGN KEY REFERENCES DETAI(MSDT), 
	DIEM FLOAT NOT NULL,
	PRIMARY KEY(MSGV, MSDT)
)

-- Bảng HOIDONG
CREATE TABLE HOIDONG(
	MSHD INT PRIMARY KEY, 
	PHONG CHAR(3), 
	TGBD SMALLDATETIME,
	NGAYHD SMALLDATETIME NOT NULL, 
	TINHTRANG NVARCHAR(30) NOT NULL,
	MSGV CHAR(5) FOREIGN KEY REFERENCES GIAOVIEN(MSGV)
)

-- Bảng HOIDONG_GV
CREATE TABLE HOIDONG_GV(
	MSHD INT  FOREIGN KEY REFERENCES HOIDONG(MSHD), 
	MSGV CHAR(5) FOREIGN KEY REFERENCES GIAOVIEN(MSGV),
	PRIMARY KEY(MSHD, MSGV)
)

-- Bảng HOIDONG_DT
CREATE TABLE HOIDONG_DT(
	MSHD INT FOREIGN KEY REFERENCES HOIDONG(MSHD), 
	MSDT CHAR(6) FOREIGN KEY REFERENCES DETAI(MSDT), 
	QUYETDINH NCHAR(10),
	PRIMARY KEY(MSHD, MSDT)
)

-- Chuyển đổi ngày tháng
SET DATEFORMAT DMY

-- Nhập dữ liệu cho các bảng
-- Bảng SINHVIEN
INSERT INTO SINHVIEN VALUES('13520001',N'Nguyễn Văn An','0906762255','SE103.U32',N'THỦ ĐỨC')
INSERT INTO SINHVIEN VALUES('13520002',N'Phan Tấn Đạt','0975672350','IE204.T21',N'QUẬN 1')
INSERT INTO SINHVIEN VALUES('13520003',N'Nguyễn Anh Hải','0947578688','IE205.R12',N'QUẬN 9')
INSERT INTO SINHVIEN VALUES('13520004',N'Phạm Tài','0956757869','IE202.A22',N'QUẬN 1')
INSERT INTO SINHVIEN VALUES('13520005',N'Lê Thúy Hằng','0976668688','SE304.E22',N'THỦ ĐỨC')
INSERT INTO SINHVIEN VALUES('13520006',N'Ưng Hồng Ân','0957475898','IE208.F33',N'QUẬN 2')

-- Bảng DETAI
INSERT INTO DETAI VALUES('97001',N'Quản lý thư viện')
INSERT INTO DETAI VALUES('97002',N'Nhận dạng vân tay')
INSERT INTO DETAI VALUES('97003',N'Bán đấu giá trên mạng')
INSERT INTO DETAI VALUES('97004',N'Quản lý siêu thị')
INSERT INTO DETAI VALUES('97005',N'Xử lý ảnh')
INSERT INTO DETAI VALUES('97006',N'Hệ giải toán thông minh')

-- Bảng SV_DETAI
INSERT INTO SV_DETAI VALUES('13520001','97004')
INSERT INTO SV_DETAI VALUES('13520002','97005')
INSERT INTO SV_DETAI VALUES('13520003','97001')
INSERT INTO SV_DETAI VALUES('13520004','97002')
INSERT INTO SV_DETAI VALUES('13520005','97003')
INSERT INTO SV_DETAI VALUES('13520006','97005')

-- Bảng HOCHAM
INSERT INTO HOCHAM VALUES(1,N'PHÓ GIÁO SƯ')
INSERT INTO HOCHAM VALUES(2,N'GIÁO SƯ')

-- Bảng GIAOVIEN
INSERT INTO GIAOVIEN VALUES('00201',N'Trần Trung',N'Bến Tre','35353535',1,'2020')
INSERT INTO GIAOVIEN VALUES('00202',N'Nguyễn Văn An',N'Tiền Giang','67868688',1,'2016')
INSERT INTO GIAOVIEN VALUES('00203',N'Trần Thu Trang',N'Cần Thơ','74758687',1,'2019')
INSERT INTO GIAOVIEN VALUES('00204',N'Nguyễn Thị Loan',N'TP. HCM','56575868',2,'2021')
INSERT INTO GIAOVIEN VALUES('00205',N'Chu Tiến',N'Hà Nội','46466646',2,'2022')

-- Bảng HOCVI
INSERT INTO HOCVI VALUES(1,N'Kỹ sư')
INSERT INTO HOCVI VALUES(2,N'Cử Nhân')
INSERT INTO HOCVI VALUES(3,N'Thạc sĩ')
INSERT INTO HOCVI VALUES(4,N'Tiến sĩ')
INSERT INTO HOCVI VALUES(5,N'Tiến sĩ Khoa học')

-- Bảng CHUYENNGANH
INSERT INTO CHUYENNGANH VALUES(1,N'Công nghệ Web')
INSERT INTO CHUYENNGANH VALUES(2,N'Mạng xã hội')
INSERT INTO CHUYENNGANH VALUES(3,N'Quản lý CNTT')
INSERT INTO CHUYENNGANH VALUES(4,N'GIS')

-- Bảng GV_HV_CN
INSERT INTO GV_HV_CN VALUES('00201',1,1,'2013')
INSERT INTO GV_HV_CN VALUES('00201',1,2,'2013')
INSERT INTO GV_HV_CN VALUES('00201',2,1,'2014')
INSERT INTO GV_HV_CN VALUES('00202',3,2,'2013')
INSERT INTO GV_HV_CN VALUES('00203',2,4,'2014')
INSERT INTO GV_HV_CN VALUES('00204',3,2,'2014')

-- Bảng GV_HDDT
INSERT INTO GV_HDDT VALUES('00201','97001',8)
INSERT INTO GV_HDDT VALUES('00202','97002',7)
INSERT INTO GV_HDDT VALUES('00205','97001',9)
INSERT INTO GV_HDDT VALUES('00204','97004',7)
INSERT INTO GV_HDDT VALUES('00203','97005',9)

-- Bảng GV_PBDT
INSERT INTO GV_PBDT VALUES('00201','97005',8)
INSERT INTO GV_PBDT VALUES('00202','97001',7)
INSERT INTO GV_PBDT VALUES('00205','97004',9)
INSERT INTO GV_PBDT VALUES('00204','97003',7)
INSERT INTO GV_PBDT VALUES('00203','97002',9)

-- Bảng GV_UVDT
INSERT INTO GV_UVDT VALUES('00205','97005',8)
INSERT INTO GV_UVDT VALUES('00202','97005',7)
INSERT INTO GV_UVDT VALUES('00204','97005',9)
INSERT INTO GV_UVDT VALUES('00203','97001',7)
INSERT INTO GV_UVDT VALUES('00204','97001',9)
INSERT INTO GV_UVDT VALUES('00205','97001',8)
INSERT INTO GV_UVDT VALUES('00203','97003',7)
INSERT INTO GV_UVDT VALUES('00201','97003',9)
INSERT INTO GV_UVDT VALUES('00202','97003',7)
INSERT INTO GV_UVDT VALUES('00201','97004',9)
INSERT INTO GV_UVDT VALUES('00202','97004',8)
INSERT INTO GV_UVDT VALUES('00203','97004',7)
INSERT INTO GV_UVDT VALUES('00201','97002',9)
INSERT INTO GV_UVDT VALUES('00204','97002',7)
INSERT INTO GV_UVDT VALUES('00205','97002',9)

-- Bảng HOIDONG
INSERT INTO HOIDONG VALUES(1,'002','7:00','29/11/2014',N'Thật','00201')
INSERT INTO HOIDONG VALUES(2,'102','7:00','5/12/2014',N'Thật','00202')
INSERT INTO HOIDONG VALUES(3,'003','8:00','6/12/2014',N'Thật','00203')

-- Bảng HOIDONG_GV
INSERT INTO HOIDONG_GV VALUES(1,'00201')
INSERT INTO HOIDONG_GV VALUES(1,'00202')
INSERT INTO HOIDONG_GV VALUES(1,'00203')
INSERT INTO HOIDONG_GV VALUES(1,'00204')
INSERT INTO HOIDONG_GV VALUES(2,'00203')
INSERT INTO HOIDONG_GV VALUES(2,'00202')
INSERT INTO HOIDONG_GV VALUES(2,'00205')
INSERT INTO HOIDONG_GV VALUES(2,'00204')
INSERT INTO HOIDONG_GV VALUES(3,'00201')
INSERT INTO HOIDONG_GV VALUES(3,'00202')
INSERT INTO HOIDONG_GV VALUES(3,'00203')
INSERT INTO HOIDONG_GV VALUES(3,'00204')

-- Bảng HOIDONG_DT
INSERT INTO HOIDONG_DT VALUES(1,'97001',N'Được')
INSERT INTO HOIDONG_DT VALUES(1,'97002',N'Được')
INSERT INTO HOIDONG_DT VALUES(2,'97001',N'Không')
INSERT INTO HOIDONG_DT VALUES(2,'97004',N'Không')
INSERT INTO HOIDONG_DT VALUES(1,'97005',N'Được')
INSERT INTO HOIDONG_DT VALUES(3,'97001',N'Không')
INSERT INTO HOIDONG_DT VALUES(3,'97002',N'Được')


CREATE PROCEDURE Proc_insert_GV_1 
		@msgv smallint, @tengv nvarchar(30), 
		@diachi nvarchar(50), @sdt varchar(10), 
		@mshh int, @namhh smalldatetime
as
	if EXISTS(SELECT * FROM HOCHAM WHERE MSHH=@mshh)
	begin 
		INSERT INTO GIAOVIEN VALUES(@msgv, @tengv, @diachi, @sdt, @mshh, @namhh)
		print N'Đã Chèn thành công!!'
	end
	else
	begin
		print N'Chèn thất bại. Không tìm thấy mã học hàm'
		return 0
	end


CREATE PROCEDURE Proc_insert_GV_2 
				@msgv smallint, 
				@tengv nvarchar(30), @diachi nvarchar(50), 
				@sdt varchar(10), @mshh int, @namhh smalldatetime
as
	if NOT(EXISTS(SELECT * FROM  GIAOVIEN WHERE MSGV=@msgv))
	begin 
		INSERT INTO GIAOVIEN VALUES(@msgv, @tengv, @diachi, @sdt, @mshh, @namhh)
		print N'Đã Chèn thành công!!'
	end
	else
	begin
		print N'Chèn thất bại. Trùng mã số giáo viên'
		return 0
	end



CREATE PROCEDURE Proc_insert_GV_3
				@msgv smallint, 
				@tengv nvarchar(30), @diachi nvarchar(50), 
				@sdt varchar(10), @mshh int, @namhh smalldatetime
as
	if NOT(EXISTS(SELECT * FROM HOCHAM WHERE MSHH=@mshh))
	begin
		print N'Chèn thất bại. Không tìm thấy mã học hàm'
		return 0
	end
	else
	if NOT(EXISTS(SELECT * FROM  GIAOVIEN WHERE MSGV=@msgv))
	begin 
		INSERT INTO GIAOVIEN VALUES(@msgv, @tengv, @diachi, @sdt, @mshh, @namhh)
		print N'Đã Chèn thành công!!'
	end
	else
	begin
		print N'Chèn thất bại. Trùng mã số giáo viên'
		return 1
	end
---- 1b. 1
CREATE PROC DemGVHV_2 @TenHV NVARCHAR(20), @SLGV INT = 0 OUT
AS
	IF EXISTS( SELECT * FROM HOCVI WHERE TENHV = @TenHV)
		SELECT @SLGV = COUNT(DISTINCT MSGV)
		FROM  HOCVI H JOIN GV_HV_CN G ON H.MSHV = G.MSHV
		WHERE TENHV = @TenHV
	ELSE
	BEGIN
		SET @SLGV = 0
		PRINT N'Không tồn tại tên học vị'
		RETURN 0
	END

select * from HOCVI
select * FROM  HOCVI H JOIN GV_HV_CN G ON H.MSHV = G.MSHV

DECLARE @SoLuongGV INT
EXEC DemGVHV_2 @TenHV = N'Tiến sĩ', @SLGV = @SoLuongGV OUT
PRINT CONCAT(N'Số lượng GV: ', @SoLuongGV)

DECLARE @SoLuongGV INT
EXEC DemGVHV_2 @TenHV = N'Tiến sĩ Khoa học', @SLGV = @SoLuongGV OUT
PRINT CONCAT(N'Số lượng GV: ', @SoLuongGV)

---- 1b.2
CREATE PROC DiemTB_DeTai @MSDT CHAR(6), @DiemTB numeric(5,2) = 0 out
AS
	IF EXISTS( SELECT * FROM DETAI WHERE MSDT = @MSDT)		
	begin	
		declare @tongdiem float = 0, @tongGV float = 0
		if (exists(select * from GV_HDDT where MSDT = @MSDT))
		begin 
			select @tongdiem = SUM(DIEM) + @tongdiem, @tongGV= COUNT(*) + @tongGV
			from GV_HDDT
			WHERE MSDT=@MSDT
		end
		if (exists(select * from GV_PBDT where MSDT = @MSDT))
		begin 
			select @tongdiem = SUM(DIEM) + @tongdiem, @tongGV= COUNT(*) + @tongGV
			from GV_PBDT
			WHERE MSDT=@MSDT
		end
		if (exists(select * from GV_UVDT where MSDT = @MSDT))
		begin 
			select @tongdiem = SUM(DIEM) + @tongdiem, @tongGV= COUNT(*) + @tongGV
			from GV_UVDT
			WHERE MSDT=@MSDT
		end
		set @DiemTB = @tongdiem / @tongGV
		print N'ĐTB của đề tài có mã ' + @msdt + N' là: '+ CAST(@diemTB AS VARCHAR(50))
	end

	ELSE
	BEGIN
		SET @DiemTB = 0
		PRINT N'Không tồn tại đề tài'
		RETURN 0
	END

Select * FROM DETAI


DECLARE @diemTB numeric(5,2)
EXEC DiemTB_DeTai @MSDT = 97000 , @DiemTB = @diemTB OUT

--- 1b.3
CREATE PROC KiemTraGV @TENGV nvarchar(30), @SODT VARCHAR(10) = 0 OUT
AS
begin
	IF EXISTS( SELECT * FROM GIAOVIEN WHERE TENGV = @TENGV)
	begin 
		declare @SoGV int = 0
		DECLARE @DanhSachSDT NVARCHAR(MAX);
		Select @SoGV = COUNT(MSGV)
		from  GIAOVIEN
		WHERE TENGV = @TENGV

		IF @SoGV = 1
		begin
			Select @SODT = SODT
			from  GIAOVIEN
			WHERE TENGV = @TENGV
			print N'Số giáo viên có tên  ' + @TENGV + N' là: '+ CAST(@SoGV AS VARCHAR(50))
			Print CAST(@SODT AS VARCHAR(50))
		end
		IF @SoGV > 1
		begin
			SELECT @DanhSachSDT = STRING_AGG(SODT, ', ') 
			FROM GIAOVIEN 
			WHERE TENGV = @TenGV;
			print N'Số giáo viên có tên  ' + @TENGV + N' là: '+ CAST(@SoGV AS VARCHAR(50))
			Print CONCAT(@SoGV, N'số điện thoại giáo viên trùng tên: ', @DanhSachSDT);
		end
end 
	else
	BEGIN
		SET @SODT = 0
		PRINT N'Không tồn giáo viên'
		RETURN 0
	END
end

drop proc KiemTraGV
Select * FROM GIAOVIEN
insert into GIAOVIEN values (N'00209',N'Trần Trung',N'Đà Nẵng',N'12345694',2,'2020-01-01 00:00:00')
DECLARE @soDT varchar(10)
EXEC KiemTraGV @TENGV = N'Trần Trung' , @SODT = @soDT OUT

DECLARE @soDT varchar(10)
EXEC KiemTraGV @TENGV = N'Nguyễn Văn An' , @SODT = @soDT OUT

DECLARE @soDT varchar(10)
EXEC KiemTraGV @TENGV = N'Nguyễn Thành Đạt' , @SODT = @soDT OUT

-- b1.4
Create proc DiemTB_DeTaiHD @MSHD int , @DiemTB numeric(5,2) = 0 out
AS
begin 
	IF EXISTS( SELECT * FROM HOIDONG WHERE MSHD = @MSHD)
	begin 
		DECLARE @DanhSachDT NVARCHAR(MAX) = '';
		DECLARE @DanhSachDiemDT NVARCHAR(MAX) = '';

		DECLARE @TempTable TABLE (
			MSDT NVARCHAR(50),
			DiemDT NUMERIC(5,2)
		);

		INSERT INTO @TempTable (MSDT, DiemDT)
		SELECT 
			hd.MSDT, 
			(SUM(uv.DIEM) + SUM(hddt.DIEM) + SUM(pb.DIEM)) / (COUNT(*) * 3) AS DiemDT
		FROM HOIDONG_DT hd 
		JOIN GV_UVDT uv ON hd.MSDT = uv.MSDT 
		JOIN GV_HDDT hddt ON hd.MSDT = hddt.MSDT
		JOIN GV_PBDT pb ON hd.MSDT = pb.MSDT
		WHERE hd.MSHD = @MSHD
		GROUP BY hd.MSDT;

		SELECT 
			@DanhSachDT = STRING_AGG(MSDT, ', '),
			@DanhSachDiemDT = STRING_AGG(CAST(DiemDT AS NVARCHAR), ', ')
		FROM @TempTable;

		-- Xuất kết quả
		PRINT N'Hội đồng ' + CAST(@MSHD AS NVARCHAR) + N' có các đề tài là: ' + @DanhSachDT;
		PRINT N'Điểm trung bình từng đề tài lần lượt là: ' + @DanhSachDiemDT;
	end
	else
	BEGIN
		SET @DiemTB = 0
		PRINT N'Không tồn hội dồng'
		RETURN 0
	END
end

drop proc DiemTB_DeTaiHD
 
 
DECLARE @TB numeric(5,2)
EXEC DiemTB_DeTaiHD @MSHD = 1 , @DiemTB = @TB OUT

DECLARE @TB numeric(5,2)
EXEC DiemTB_DeTaiHD @MSHD = 2 , @DiemTB = @TB OUT

DECLARE @TB numeric(5,2)
EXEC DiemTB_DeTaiHD @MSHD = 3 , @DiemTB = @TB OUT

DECLARE @TB numeric(5,2)
EXEC DiemTB_DeTaiHD @MSHD = 4 , @DiemTB = @TB OUT

--- Bài 2.1
create trigger Trigger_del_DETAI 
on DETAI instead of DELETE
as
begin 
	if (@@ROWCOUNT = 0 )
	begin 
		print N'Lỗi. Bảng DETAI không chứa dữ liệu'
		return
	end
	else
	begin 
		delete SV_DETAI
		from SV_DETAI t1, deleted t2
		where t1.MSDT = t2.MSDT
		
		delete GV_HDDT
		from GV_HDDT t1, deleted t2
		where t1.MSDT = t2.MSDT
		
		delete GV_PBDT
		from GV_PBDT t1, deleted t2
		where t1.MSDT = t2.MSDT

		delete GV_UVDT
		from GV_UVDT t1, deleted t2
		where t1.MSDT = t2.MSDT

		delete HOIDONG_DT
		from HOIDONG_DT t1, deleted t2
		where t1.MSDT = t2.MSDT

		delete DETAI
		from DETAI t1, deleted t2
		where t1.MSDT = t2.MSDT
		
		print N'Đã xóa dữ liệu thành công'
	end
end

select * from DETAI
Delete from DETAI where MSDT = '97007'

--- Bài 2.2
create trigger Trigger_1HD_10DT on HOIDONG_DT
for insert, update
as
begin
	if ( select COUNT(*)
		from  HOIDONG_DT t1, inserted t2
		where t1.MSHD = t2.MSHD) > 10
	begin
		print N'Lỗi. Hội đồng đã có đủ đề tài'
		rollback transaction
	end
end

select MSHD, count(*) from HOIDONG_DT
group by MSHD

create trigger Trigger_1DT_3SV on SV_DETAI
for insert, update
as
begin
	if ( select COUNT(*)
		from  SV_DETAI t1, inserted t2
		where t1.MSDT = t2.MSDT) > 3
	begin
		print N'Lỗi. Đề tài đã có đủ sinh viên'
		rollback transaction
	end
end

select MSDT, count(*) as SốSV from SV_DETAI
group by MSDT

INSERT INTO SV_DETAI VALUES('13520003','97005')


create trigger Trigger_del_GIAOVIEN
on GIAOVIEN instead of DELETE
as
begin 
	if (@@ROWCOUNT = 0 )
	begin 
		print N'Lỗi. Bảng GIAOVIEN không chứa dữ liệu'
		return
	end
	else
	begin 
		delete HOIDONG_GV
		from HOIDONG_GV t1, deleted t2
		where t1.MSGV = t2.MSGV
		
		update HOIDONG
		set MSGV = null
		from HOIDONG t1, deleted t2
		where t1.MSGV = t2.MSGV
		
		delete GV_UVDT
		from GV_UVDT t1, deleted t2
		where t1.MSGV = t2.MSGV

		delete GV_HDDT
		from GV_HDDT t1, deleted t2
		where t1.MSGV = t2.MSGV

		delete GV_PBDT
		from GV_PBDT t1, deleted t2
		where t1.MSGV = t2.MSGV

		delete GV_HV_CN
		from GV_HV_CN t1, deleted t2
		where t1.MSGV = t2.MSGV

		delete GIAOVIEN
		from GIAOVIEN t1, deleted t2
		where t1.MSGV = t2.MSGV
		
		print N'Đã xóa dữ liệu thành công'
	end
end

select * from GIAOVIEN
drop trigger Trigger_del_GIAOVIEN
Delete from GIAOVIEN where MSGV = '00201'


--- Bai tập làm thêm ----
--- Bài tập 1. THỦ TỤC LƯU TRỮ
--- 1. Đưa vào MSHD trả ra: Tên chủ tịch hội đồng và SDT, nếu không tìm thấy trả về 0.
CREATE PROC Tra_HOIDONG @MSHD CHAR(6), @TenGV NVARCHAR(30) OUT, @SDT VARCHAR(10) OUT
AS
	IF EXISTS( SELECT * FROM HOIDONG WHERE MSHD = @MSHD)		
	begin	
		SELECT @TenGV = TENGV, @SDT = SODT
		FROM HOIDONG h join GIAOVIEN g on h.MSGV = g.MSGV
		where MSHD = @MSHD
		print N'Giáo viên có tên là: ' + @TenGV
		print N'Có số điện thoại là: ' + @SDT
	end

	ELSE
	BEGIN
		PRINT N'Không tồn tại hội đồng'
		RETURN 0
	END

select *  from HOIDONG

DECLARE @Ten nvarchar(30), @SoDT nvarchar(10)
EXEC Tra_HOIDONG @MSHD = 2 , @TenGV = @Ten OUT, @SDT = @SoDT OUT

DECLARE @Ten nvarchar(30), @SoDT nvarchar(10)
EXEC Tra_HOIDONG @MSHD = 3 , @TenGV = @Ten OUT, @SDT = @SoDT OUT

-----2.
Create proc Tra_GV_HDDT_PBDT @TenGV nvarchar(30) , @SoDTHD int = 0 out, @SoDTPB int = 0 out
AS
begin 
	IF EXISTS( SELECT * FROM GIAOVIEN WHERE TENGV = @TenGV)
	begin 
		declare @SoGV int = 0
		DECLARE @DanhSachSoDTHD NVARCHAR(MAX);
		DECLARE @DanhSachSoDTPB NVARCHAR(MAX);
		DECLARE @DanhSachMAGV NVARCHAR(MAX);
		Select @SoGV = COUNT(MSGV)
		from  GIAOVIEN
		WHERE TENGV = @TENGV

		IF @SoGV = 1
		begin
			Select @SoDTHD = COUNT(MSDT)
			from  GIAOVIEN gv join GV_HDDT hddt on gv.MSGV = hddt.MSGV
			WHERE TENGV = @TENGV
			Select @SoDTPB = COUNT(MSDT)
			from  GIAOVIEN gv join GV_PBDT pb on gv.MSGV = pb.MSGV
			WHERE TENGV = @TENGV
			print N'Số giáo viên có tên  ' + @TENGV + N' là: '+ CAST(@SoGV AS VARCHAR(50))
			print N'Số đề tài hướng dẫn của giáo viên có tên  ' + @TENGV + N' là: '+ CAST(@SoDTHD AS VARCHAR(50))
			print N'Số đề tài phản biện của giáo viên có tên  ' + @TENGV + N' là: '+ CAST(@SoDTPB AS VARCHAR(50))

		end
		IF @SoGV > 1
		begin

			SELECT @DanhSachMAGV = STRING_AGG(MSGV, ', ') 
			FROM GIAOVIEN 
			WHERE TENGV = @TenGV;

		-- Tính danh sách số đề tài hướng dẫn
			WITH Temp_DTHD AS (
				SELECT gv.MSGV, COUNT(MSDT) AS SoLuong
				FROM GIAOVIEN gv
				LEFT OUTER JOIN GV_HDDT hddt ON gv.MSGV = hddt.MSGV
				WHERE gv.TENGV = @TenGV
				GROUP BY gv.MSGV
			)
			SELECT @DanhSachSoDTHD = STRING_AGG(CAST(SoLuong AS NVARCHAR), ', ')
			FROM Temp_DTHD;

			-- Tính danh sách số đề tài phản biện
			WITH Temp_DTPB AS (
				SELECT gv.MSGV, COUNT(MSDT) AS SoLuong
				FROM GIAOVIEN gv
				LEFT OUTER JOIN  GV_PBDT pb ON gv.MSGV = pb.MSGV
				WHERE gv.TENGV = @TenGV
				GROUP BY gv.MSGV
			)
			SELECT @DanhSachSoDTPB = STRING_AGG(CAST(SoLuong AS NVARCHAR), ', ')
			FROM Temp_DTPB;
			print N'Số giáo viên có tên  ' + @TENGV + N' là: '+ CAST(@SoGV AS VARCHAR(50))
			print N'Các giáo viên có tên  ' + @TENGV + N' có MSGV lần lượt là:' + @DanhSachMAGV
			print N'Số đề tài được các giáo viên hướng dẫn lần lượt là:' + @DanhSachSoDTHD
			print N'Số đề tài được các giáo viên phản biện lần lượt là:' + @DanhSachSoDTPB
		end
	end
	else
	BEGIN
		
		PRINT N'Không tồn giáo viên'
		RETURN 0
	END
end



select * from GIAOVIEN
---insert into GIAOVIEN values (N'00207',N'Trần Thu Trang',N'Đà Nẵng',N'12345694',2,'2020-01-01 00:00:00')



DECLARE @OUT1 int, @OUT2 int
EXEC Tra_GV_HDDT_PBDT @TenGV = N'Nguyễn Thị Loan' , @SoDTHD = @OUT1 OUT, @SoDTPB = @OUT2 OUT

 -- DECLARE @OUT1 int, @OUT2 int
EXEC Tra_GV_HDDT_PBDT @TenGV = N'Nguyễn Văn An' , @SoDTHD = @OUT1 OUT, @SoDTPB = @OUT2 OUT

 -- DECLARE @OUT1 int, @OUT2 int
EXEC Tra_GV_HDDT_PBDT @TenGV = N'Trần Thu Trang' , @SoDTHD = @OUT1 OUT, @SoDTPB = @OUT2 OUT


-- Bài tập 2. TRIGGER
-- 1. Tạo Trigger thỏa mãn ràng buộc là một giáo viên muốn có học hàm PGS phải là tiến sĩ
drop trigger trg_ins_udt_hochamGV
create trigger trg_ins_udt_hochamGV on GIAOVIEN
for insert, update
as
begin
	declare @hocvi nvarchar(20)
	select @hocvi = TENHV 
	from inserted ist join GV_HV_CN  hv on ist.MSGV = hv.MSGV
		join HOCVI hocvi on hv.MSHV = hocvi.MSHV
	declare @hocham nvarchar(20)
	select @hocham = TENHH from inserted ist join HOCHAM hh on ist.MSHH = hh.MSHH
	if ( @hocham = N'PHÓ GIÁO SƯ' )
	begin 
		if (@hocvi = N'Tiến sĩ')
		begin
			print N' '
		end
		else
		begin 
		print N'Nhập dữ liệu không thành công: một giáo viên muốn có học hàm PHÓ GIÁO SƯ phải là tiến sĩ'
			rollback transaction
			return 
		end
	end
	print N'Nhập dữ liệu thành công'
end

insert into GIAOVIEN values (N'00223',N'Trần Thu Trang',N'Đà Nẵng',N'12345694',1,'2020-01-01 00:00:00')

-- cau 2
create trigger trg_ins_udt_namhochamGV on GIAOVIEN
for insert, update
as
begin
	declare @namhocvi smalldatetime
	select @namhocvi = NAM 
	from inserted ist join GV_HV_CN  hv on ist.MSGV = hv.MSGV
	declare @namhocham smalldatetime
	select @namhocham = NAMHH from inserted ist 
	if (YEAR(@namhocvi) > YEAR(@namhocham))
		begin 
		print N'Nhập dữ liệu không thành công: năm học vị phải nhỏ hơn hoặc bằng năm học hàm'
			rollback transaction
			return 
		end
	print N'Nhập dữ liệu thành công'
end

select * 
from GIAOVIEN ist join GV_HV_CN  hv on ist.MSGV = hv.MSGV

select * from GIAOVIEN

update GIAOVIEN
set NAMHH = '2012'
where MSGV = 00202