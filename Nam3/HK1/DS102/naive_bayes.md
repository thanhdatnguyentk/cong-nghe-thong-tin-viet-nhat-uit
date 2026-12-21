['sản phẩm A rất tốt', 'positive'],
['tôi không thích sản phẩm A', 'negative'],
['màu_sắc của A thật tốt', 'positive'],
['sản _phẩm A thật kinh_khủng', 'negative']

['sản_phẩm A khá tốt'],
['màu_sắc quá kinh_khủng']

P(neg) = 2/4  | P(pos) = 2/4

V = {San_pham, A , rất , tốt, tôi, không , thich , màu_sắc, của thật, kinh_khủng, khá, quá}

|V| = 13

Class | Pos | San_phẩm | A    | rất | tốt | tôi  |không| thích  | màu_sắc | của | that | kinh_khung | khá | quá
      | x1  |    1     | 1    | 1   | 1   |  0   | 0   | 0      |  0      
      | x3  |    0     | 1    | 0   | 1   | 0    | 0   | 0      |  1      |  1
Total |     |    1     | 2    |  1  | 2   |  0   | 0   | 0      |  1      |  1  |  1   |   0        | 0   | 0  => Np = 9
=> lamdaPos |    2/22  | 3/22 | 2/22| 3/22| 1/22 | 1/22| 1/22   | 2/22    | 2/22| 2/22 | 1/22       | 1/22| 1/22


Class | Neg | San_phẩm | A    | rất | tốt | tôi  |không| thích  | màu_sắc | của | that | kinh_khung | khá | quá
      | x2  |    1     | 1    | 0   | 0   |  1   | 1   | 1      |  0      | 0   |  0   |      0     | 0  | 0
      | x4  |    1     | 1    | 0   | 0   | 0    | 0   | 0      |  0      | 0   |  1   |      1     | 0  | 0
Total |     |    2     | 2    | 0   | 0   |  1   | 1   | 1      |  0      | 0   |  1   |      1     | 0  | 0 => Nn = 9
=> lamdaNeg |    3/22  | 3/22 | 1/22| 1/22| 2/22 | 2/22| 2/22   | 1/22    | 1/22| 2/22 | 2/22       | 1/22| 1/22

Class | Pos | San_phẩm | A    | rất | tốt | tôi  |không| thích  | màu_sắc | của | that | kinh_khung | khá | quá

     | San_phẩm | A    | rất | tốt | tôi  |không| thích  | màu_sắc | của | that | kinh_khung | khá | quá
X5   |    1     | 1    | 0   | 1   | 0    | 0   | 0      |  0      | 0   |  0   |      0     | 1  | 0

p(P|X5) = 2/4 * 2/22 * 3/22 * 3/22 * 1/22 = 3.84 * 10e-5
p(N|X5) = 2/4 * 3/22 * 3/22 * 1/22 * 1/22 = 1.92 * 10e-5

 => X5 = Positive


X6   |    0     | 0    | 0   | 0   | 0    | 0   | 0      |  1      | 0   |  0   |      1     | 0  | 1
    
p(P|X6) = 2/4 * 2/22 * 1/22 * 1/22  = 9.39 *10e-5
p(N|X6) = 2/4  * 1/22 * 2/22 * 1/22 = 9.39 *10e-5

=> X6 = Trung tính