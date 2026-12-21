create database Co_so_chan_nuoi
use Co_so_chan_nuoi
go

create table CSCHANNUOI(
	MACS varchar(5) not null,
	TENCS varchar(30),
	LOAICS varchar(30),
	NGDAIDIEN varchar(30),
	NGTL smalldatetime,
	DTHOAI varchar(10)
)

create table GIONGVN(
	MAGIONG varchar(5) not null,
	TENNGUON varchar(30),
	LOAIVN varchar(30)
)

create table DIEUKIENCN(
	MADK varchar(5) not null,
	MACS varchar(5),
	QUYMO int,
	KCXLCT int,
	KCKDC int
)

create table GPCN(
	MAGP varchar(5) not null ,
	MACS varchar(5),
	NGCAP varchar(30),
	SOGP varchar(30),
	SOGIONG int
)

create table CTGP(
	MAGP varchar(5),
	MAGIONG varchar(5),
	SL int
)

create table DOTCN(
	MADOTCN varchar(5) not null,
	MACS varchar(5),
	MAGIONG varchar(5),
	SLVN int,
	NGBD smalldatetime,
	PHGTHUC varchar(30),
	NGXUATDK smalldatetime
)

go
alter table CSCHANNUOI add constraint pk_cschannuoi primary key (MACS)
alter table GIONGVN add constraint pk_giongvn primary key (MAGIONG)
alter table DIEUKIENCN add constraint pk_dieukiencn primary key (MADK)
alter table GPCN add constraint pk_gpcn primary key (MAGP)
alter table DOTCN add constraint pk_dotcn primary key (MADOTCN)

alter table DIEUKIENCN add constraint fk_dieukiencn_macs foreign key (MACS) references CSCHANNUOI(MACS)
alter table GPCN add constraint fk_gpcn_macs foreign key (MACS) references CSCHANNUOI(MACS)
alter table CTGP add constraint fk_ctgp_magp foreign key (MAGP) references GPCN(MAGP)
alter table CTGP add constraint fk_ctgp_magiong foreign key (MAGIONG) references GIONGVN(MAGIONG)
alter table DOTCN add constraint fk_dotcn_macs foreign key (MACS) references  CSCHANNUOI(MACS)
alter table DOTCN add constraint fk_dotcn_magiong foreign key (MAGIONG) references  GIONGVN(MAGIONG)

insert into CTGP values
('GP001', 'G001',10),
('GP001', 'G001',10)

set dateformat dmy
insert into GPCN values
('GP001', 'CS001', '10/10/2020', 1, '42/001/2020/DKCN'),
('GP002', 'CS001', '8/9/2020', 2, '43/001/2020/DKCN'),
('GP003', 'CS002', '4/6/2010', 4, '2/002/2010/DKCN')

insert into DIEUKIENCN values
('DK001', 'CS001', 10, 250, 300),
('DK002', 'CS001', 10, 200, 350),
('DK003', 'CS003', 30, 350, 400)

insert into GIONGVN values
('G001','Bo vang vietnam', 'Bo'),
('G002','Bo bay nui', 'Bo'),
('G003','De nui Ninh Binh', 'De')

insert into CSCHANNUOI values
('CS001','Hoang Mai','Nong ho','Nguyen Thanh Son','19/10/2019','0971507394'),
('CS002','Cong tu TNHH Phung Dau Son','Trang trai quy mo lon','Pham The Hung','29/10/2009','0364266792'),
('CS003','Green Farm','Trang trai quy mo nho','Ho Trung Dai','15/09/2018','0356266782')


insert into CTGP values
('GP002', 'G003',10)

insert into DOTCN values
('D001','CS001','G001',5,'15/06/2021', 'tha tu do','15/05/2023'),
('D002','CS001','G002',5,'15/07/2021', 'tha tu do','10/05/2023'),
('D003','CS003','G001',25,'20/09/2021', 'tha tu do','10/03/2022')

-- 3 Số lượng vật nuôi từ 100 trở lên không được phép chăn nuôi theo phương thức “thả tự do” 
alter table DOTCN add constraint ck_dotcn_pthuc check ( SLVN < 100 or PHGTHUC != 'tha tu do')

-- 4 Hiện thực ràng buộc toàn vẹn sau: các giống của loại vật nuôi "Bo" có thời gian xuất dự kiến cách ngày bắt đầu nuôi ít nhất 12 tháng (1.5đ). 
create trigger trg_check_bo 
on GIONGVN 
after update
as if exists (select 1 from inserted where  inserted.LOAIVN ='Bo')
begin
	declare @NGBD smalldatetime, @NGXDK smalldatetime
	select @NGBD = d.NGBD, @NGXDK = d.NGXUATDK
	from inserted ist join DOTCN d on ist.MAGIONG = d.MAGIONG
	if not (month(@NGBD) + month(@NGXDK) < 12 and YEAR(@NGXDK) - YEAR(@NGBD) >= 1 )
		begin
			PRINT 'các giống của loại vật nuôi "Bo" có thời gian xuất dự kiến cách ngày bắt đầu nuôi ít nhất 12 tháng';
			ROLLBACK;
		end;
	end;

create trigger trg_dotcn_check_bo
on DOTCN
after insert, update
as 
begin 
	declare @NGBD smalldatetime, @NGXDK smalldatetime, @GIONGVN varchar(30)
	select @NGBD = ist.NGBD, @NGXDK = ist.NGXUATDK, @GIONGVN = gvn.LOAIVN
	from inserted ist join GIONGVN gvn on ist.MAGIONG = gvn.MAGIONG
	if (@GIONGVN = 'Bo') and not (month(@NGBD) + month(@NGXDK) < 12 and YEAR(@NGXDK) - YEAR(@NGBD) >= 1 )
	begin
			PRINT 'các giống của loại vật nuôi "Bo" có thời gian xuất dự kiến cách ngày bắt đầu nuôi ít nhất 12 tháng';
			ROLLBACK;
		end;
	end;

-- 5 Tìm các giống vật nuôi (MAGIONG, TENGIONG) thuộc loại “Bo” được chăn nuôi theo phương thức “thả tự do” dự kiến xuất trong tháng 12/2024 (1đ).
select gvn.MAGIONG, gvn.TENNGUON from GIONGVN gvn join DOTCN dcn on gvn.MAGIONG = dcn.MAGIONG
where gvn.LOAIVN = 'Bo' and dcn.PHGTHUC = 'tha tu do' and MONTH(dcn.NGXUATDK) = 12 and YEAR(dcn.NGXUATDK) = 2024

-- Tìm cơ sở chăn nuôi (MACS, TENCS) chưa có giấy phép chăn nuôi nào được cấp cho giống vật nuôi thuộc loại “De” nhưng đã từng có đợt chăn nuôi các giống vật nuôi loại này trong năm 2024 (1đ)
select cs.MACS, cs.TENCS
from CSCHANNUOI cs join DOTCN d on cs.MACS = d.MACS join GIONGVN g on g.MAGIONG = d.MAGIONG
where cs.MACS not in (select cs1.MACS from CSCHANNUOI cs1 join GPCN gp1 on gp1.MACS = cs1.MACS join CTGP ct1 on ct1.MAGP = gp1.MAGP join GIONGVN g1 on g1.MAGIONG = ct1.MAGIONG
                       where  g.TENNGUON ='De') 
 and g.LOAIVN = 'De' and year(d.NGBD) = 2024



