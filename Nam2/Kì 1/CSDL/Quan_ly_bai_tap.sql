create database Quan_ly_bai_tap
use Quan_ly_bai_tap

create table BAITAP( 
	MABT varchar(10) not null, 
	MADK varchar(10), 
	TENBT varchar(50)
)

create table DOKHO (
	MADK varchar(10) not null, 
	DIEMDK int
)

create table NOPBAI (
	MABN varchar(10) not null, 
	MATV varchar(10), 
	MABT varchar(10), 
	NGAYNOP smalldatetime, 
	DIEMHT int
)


create table THANHVIEN (
	MATV varchar(10) not null, 
	TENTV nvarchar(50), 
	THUHANG int, 
	LOAITV varchar(50), 
	NGDK smalldatetime
)

-- create constraint
alter table BAITAP add constraint pk_baitap primary key (MABT)
alter table DOKHO add constraint pk_dokho primary key (MADK)
alter table NOPBAI add constraint pk_bainop primary key (MABN)
alter table THANHVIEN add constraint pk_thanhvien primary key (MATV)

alter table BAITAP add constraint fk_bt_dk foreign key (MADK) references DOKHO(MADK)
alter table NOPBAI add constraint fk_nb_tv foreign key (MATV) references THANHVIEN(MATV)
alter table NOPBAI add constraint fk_nb_bt foreign key (MABT) references BAITAP(MABT)

-- add values
insert into DOKHO values
('1', 20),
('2', 40),
('3', 60)

insert into BAITAP values
('BT1', 2 ,'Binary tree'),
('BT2', 1 ,'Linked list'),
('BT3', 3 ,'Hash')

set dateformat dmy
insert into THANHVIEN values
('TV1', 'Ngô Thế Phương', 70, 'Member', '28/12/2017'),
('TV2', 'Hồ Mẫn Đạt', 35, 'Moderator', '11/11/2017'),
('TV3', 'Nguyễn Tiến Lâm', 60, 'Member', '25/10/2017')

insert into NOPBAI values
('BN1', 'TV2', 'BT2', '20/10/2018', 30),
('BN2', 'TV1', 'BT3', '20/10/2018', 0),
('BN3', 'TV3', 'BT1', '21/10/2018', 20);

--- cau 3
alter table THANHVIEN add constraint ck_thanhvien check (LOAITV != 'Moderator' or (THUHANG < 40))

-- cau 4
create trigger trg_nopbai 
on NOPBAI
for insert, update
as
begin
	if exists ( select 1 DIEMHT from inserted ist join BAITAP bt on ist.MABT = bt.MABT join DOKHO dk on dk.MADK = bt.MADK
						where DIEMHT > DIEMDK)
						begin
							print 'Diem he thong phai be hong diem do kho';
							rollback;
						end;
					end;

drop trigger trg_dokho
create trigger trg_dokho
on DOKHO
for update
as
begin
	if exists ( select 1 DIEMDK from inserted ist join BAITAP bt on bt.MADK = ist.MADK join NOPBAI np on np.MABT = bt.MABT
						where DIEMHT < DIEMDK)
						begin
							print 'Diem he thong phai be hong diem do kho';
							rollback;
						end;
					end;

-- cau 5
select tv.MATV, tv.TENTV from THANHVIEN tv join NOPBAI np on tv.MATV = np.MATV
				join BAITAP bt on np.MABT = bt.MABT join DOKHO dk on dk.MADK = bt.MADK
				where (dk.MADK = '2' and DIEMHT = DIEMDK)
				order by (TENTV) ASC

-- cau 6
select distinct tv.MATV, tv.TENTV from THANHVIEN tv join NOPBAI np on tv.MATV = np.MATV
				join BAITAP bt on np.MABT = bt.MABT join DOKHO dk on dk.MADK = bt.MADK
				where (YEAR(NGDK) <= 2017)
except
select tv.MATV, tv.TENTV from THANHVIEN tv join NOPBAI np on tv.MATV = np.MATV
				join BAITAP bt on np.MABT = bt.MABT join DOKHO dk on dk.MADK = bt.MADK
				where (YEAR(NGAYNOP) =2017)

-- cau 7
select top 2 tv.MATV, tv.TENTV, sum(DIEMHT) from THANHVIEN tv join NOPBAI np on tv.MATV = np.MATV
				join BAITAP bt on np.MABT = bt.MABT join DOKHO dk on dk.MADK = bt.MADK
				where (MONTH(NGAYNOP) = 10 and YEAR(NGAYNOP) = 2018)
				group by (tv.MATV), (tv.TENTV)
				order by  sum(DIEMHT) DESC

--- cau 8
select MATV, TENTV from THANHVIEN
where not exists (
	select * from DOKHO
	where not exists(
		select * from NOPBAI join BAITAP on NOPBAI.MABT = BAITAP.MABT join DOKHO dk on BAITAP.MADK = dk.MADK
		where
			(NOPBAI.MATV = THANHVIEN.MATV and
			dk.MADK = DOKHO.MADK and
			DIEMDK = DIEMHT
			)))


insert into NOPBAI values
('BN6', 'TV2', 'BT1', '20/10/2018', 40),
('BN7', 'TV2', 'BT2', '20/10/2018', 20),
('BN8', 'TV2', 'BT3', '21/10/2018', 60);


