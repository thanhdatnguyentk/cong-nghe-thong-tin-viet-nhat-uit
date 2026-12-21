create database Quan_ly_hoi_sach
use  Quan_ly_hoi_sach

go
create table SACH(
	MASACH varchar(10) not null,
	TENSACH varchar(50),
	THELOAI varchar(50),
	TACGIA varchar(50),
	NGXB smalldatetime,
	NHAXB varchar(50)
)

create table DVTOCHUC(
	MADV varchar(10) not null,
	TENDV varchar(50),
	TENNGDD varchar(50),
	NGTL smalldatetime
)

create table SUKIEN(
	MASK varchar(10) not null,
	MASACH varchar(10),
	MADV varchar(10),
	TGBD smalldatetime,
	TGKT smalldatetime,
	DIADIEM varchar(50),
	SLDK int
)

create table NGTHAMGIA(
	MANTG varchar(10) not null,
	TENNTG varchar(50),
	GIOITINH varchar(10),
	NGSINH smalldatetime,
	NGHENGHIEP varchar(50)
)

create table THAMGIA(
	MANTG varchar(10),
	MASK varchar(10),
	VAITRO varchar(50)
)

create table DANHGIA(
	MADG varchar(10) not null,
	MANTG varchar(10),
	MASK varchar(10),
	TGDG smalldatetime,
	DIEMSO tinyint,
	NHANXET varchar(50)
)

--- tao khoa ngoai
alter table SACH add constraint pk_sach primary key (MASACH)
alter table DVTOCHUC add constraint pk_dvtochuc primary key (MADV)
alter table SUKIEN add constraint pk_sukien primary key (MASK)
alter table NGTHAMGIA add constraint pk_ngthamgia primary key (MANTG)
alter table DANHGIA add constraint pk_danhgia primary key (MADG)

alter table SUKIEN add constraint fk_sk_sach foreign key (MASACH) references SACH(MASACH)
alter table SUKIEN add constraint fk_sk_donvi foreign key (MADV) references DVTOCHUC(MADV)

alter table THAMGIA add constraint fk_tg_ntg foreign key (MANTG) references NGTHAMGIA(MANTG)
alter table THAMGIA add constraint fk_tg_mask foreign key (MASK) references SUKIEN(MASK)

alter table DANHGIA add constraint fk_dg_ntg foreign key (MANTG) references NGTHAMGIA(MANTG)
alter table DANHGIA add constraint fk_dg_mask foreign key (MASK) references SUKIEN(MASK)

--add values
set dateformat dmy

insert into SACH values
('S001', 'Tien kiep va luan hoi', 'Phat giao', 'Brian L. Weiss', '12/06/2012','Phuong dong'),
('S002', 'Giao duc Van hoa hien dai', 'Giao duc', 'Bui Thanh Huyen','12/12/2020', 'Dai hoc su pham TP.HCM'),
('S003', 'Gio dong rung ruc', 'Truyen ngan', 'Hoang Le Thuy', '20/06/2024', 'Tre');

insert into DVTOCHUC values
('DV001', 'Net nam', 'Nguyen Van Qua', '15/06/2009'),
('DV002', 'Anh Sao', 'Mai Thu Van', '20/12/2017'),
('DV003', 'Sai gon Light', 'Huynh Van Thanh', '21/09/2012');

insert into SUKIEN values
('SK001', 'S001', 'DV001', '16/04/2023 09:00:00', '16/04/2023 11:00:00', 'Dai hoc Bach Khoa TP.HCM', 100),
('SK002', 'S001', 'DV001', '16/05/2023 09:00:00', '16/05/2023 11:00:00', 'Dai hoc Bach Khoa Ha Noi', 100),
('SK003', 'S003', 'DV002', '17/05/2024 08:30:00', '17/05/2024 10:00:00', 'Nguyen Van Binh, Ben nghe, Quan 1', 150);

insert into NGTHAMGIA values
('N001', 'Huynh Van Nghe', 'Nam', '12/05/1994', 'Giao vien'),
('N002', 'Do Trong Hoan', 'Nam', '16/07/1999', 'Giang vien'),
('N003', 'Nguyen Van Ba', 'Nam', '17/02/2004', 'Sinh vien')

insert into THAMGIA values
('N001', 'SK001', 'Khach tham gia'),
('N002', 'SK001', 'Khach moi'),
('N003', 'SK002', 'Khach tham gia');

insert into DANHGIA values
('DG001', 'N001', 'SK001', '16/04/2023 11:30:00', 4, 'To chuc tot'),
('DG002', 'N002', 'SK001', '16/04/2023 11:45:00', 5, 'Tot'),
('DG003', 'N003', 'SK002', '16/05/2024 11:30:00', 3, 'Tam duoc');

-- cau 3

alter table SACH add constraint ck_nhaxb 
	check ( not (NHAXB like '%Dai hoc%' and NHAXB like '%TP.HCM%') or YEAR(NGXB) >2000);


--- cau 4
go
create trigger trg_ktr_ngtg_dg
on DANHGIA
for insert,update
as
begin 
	if exists (select 1 MANTG from inserted ist join THAMGIA tg on ist.MANTG = tg.MANTG where VAITRO = 'host')
		begin
			print 'Host khong the danh gia';
			rollback;
		end;
	end;
go
create trigger trg_ktr_ngtg_thamgia
on THAMGIA
for update
as 
begin 
if exists (select 1 MANTG from inserted ist join DANHGIA dg on ist.MANTG = dg.MANTG where VAITRO = 'host')
		begin
			print 'Host khong the danh gia';
			rollback;
		end;
	end;

--- cau5
select ngtg.MANTG, TENNTG, NGSINH from NGTHAMGIA ngtg join THAMGIA tg on ngtg.MANTG = tg.MANTG 
			join SUKIEN sk on sk.MASK = tg.MASK join SACH sach on sk.MASACH = sach.MASACH
		where (NHAXB = 'Tre' and MONTH(sk.TGBD) = 2 and YEAR(sk.TGBD) = 2023)
		order by (NGSINH) ASC

-- cau 6
select ngtg.MANTG, TENNTG from NGTHAMGIA ngtg join THAMGIA tg on ngtg.MANTG = tg.MANTG 
			join SUKIEN sk on sk.MASK = tg.MASK join SACH sach on sk.MASACH = sach.MASACH
			join DANHGIA dg on dg.MANTG = ngtg.MANTG
		where (NHAXB = 'Phuong dong' and DIEMSO >= 4)

-- cau7
select NGHENGHIEP, AVG(2024 - YEAR(NGSINH)) as TuoiTrungBinh from NGTHAMGIA
group by NGHENGHIEP

-- cau 8

-- cau 9
select MANTG, TENNTG from NGTHAMGIA ngtg
where not exists (
	select * from SUKIEN sk join SACH sach on sk.MASACH = sach.MASACH
	where ( NHAXB = 'Tre' and not exists (
			select * from THAMGIA
			where ( VAITRO = 'khach moi' and
					ngtg.MANTG = THAMGIA.MANTG and
					sk.MASK = THAMGIA.MASK
					)
				)
			)
		)


