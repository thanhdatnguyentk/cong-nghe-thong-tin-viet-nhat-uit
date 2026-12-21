import javax.swing.*;
import java.awt.*;

public class Bai1 {
    public static void main(String[] args) {
        try { UIManager.setLookAndFeel(UIManager.getSystemLookAndFeelClassName()); } catch (Exception ignored) {}
        SwingUtilities.invokeLater(() -> new LoginFrame().setVisible(true));
    }
}

// ================= JFRAME 1: ĐĂNG NHẬP =================
class LoginFrame extends JFrame {
    private JTextField txtUser;
    private JPasswordField txtPass;
    private int loginAttempts = 0;

    public LoginFrame() {
        setTitle("Login");
        setSize(320, 180);
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setLocationRelativeTo(null);
        setResizable(false);
        setLayout(null);

        JLabel lblTitle = new JLabel("Log in", SwingConstants.CENTER);
        lblTitle.setBounds(0, 10, 300, 20);
        add(lblTitle);

        JLabel lblUser = new JLabel("User");
        lblUser.setBounds(40, 45, 80, 25);
        add(lblUser);

        txtUser = new JTextField();
        txtUser.setBounds(110, 45, 140, 25);
        add(txtUser);

        JLabel lblPass = new JLabel("Password");
        lblPass.setBounds(40, 80, 80, 25);
        add(lblPass);

        txtPass = new JPasswordField();
        txtPass.setBounds(110, 80, 140, 25);
        add(txtPass);

        JButton btnOK = new JButton("OK");
        btnOK.setBounds(110, 115, 80, 25);
        add(btnOK);

        // Xử lý nút OK
        btnOK.addActionListener(e -> {
            String user = txtUser.getText();
            String pass = new String(txtPass.getPassword());

            if ("Adminuser".equals(user) && "admin".equals(pass)) {
                this.dispose(); // Đóng cửa sổ Login
                new RegistrationFrame().setVisible(true); // Mở cửa sổ Đăng ký
            } else {
                loginAttempts++;
                if (loginAttempts >= 3) {
                    JOptionPane.showMessageDialog(this, "Nhập sai quá 3 lần. Ứng dụng sẽ đóng lại!", "Lỗi", JOptionPane.ERROR_MESSAGE);
                    System.exit(0);
                } else {
                    JOptionPane.showMessageDialog(this, "Sai tên đăng nhập hoặc mật khẩu!", "Lỗi", JOptionPane.ERROR_MESSAGE);
                }
            }
        });
    }
}

// ================= JFRAME 2: NHẬP DỮ LIỆU =================
class RegistrationFrame extends JFrame {
    private JTextField txtName, txtAge;
    private JTextArea txtAddress;

    public RegistrationFrame() {
        setTitle("Đăng kí");
        setSize(400, 560);
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setLocationRelativeTo(null);
        setLayout(new BorderLayout());

        JPanel mainPanel = new JPanel(new GridBagLayout());
        GridBagConstraints gbc = new GridBagConstraints();
        gbc.fill = GridBagConstraints.HORIZONTAL;
        gbc.anchor = GridBagConstraints.WEST;

        // Title
        JLabel lblTitle = new JLabel("Accept Student Data", SwingConstants.CENTER);
        lblTitle.setFont(new Font("Tahoma", Font.BOLD, 13));
        gbc.gridx = 0; gbc.gridy = 0; gbc.gridwidth = 2;
        gbc.insets = new Insets(15, 10, 15, 10);
        mainPanel.add(lblTitle, gbc);

        gbc.gridwidth = 1;
        gbc.insets = new Insets(5, 10, 5, 10);

        // Name
        gbc.gridx = 0; gbc.gridy = 1; mainPanel.add(new JLabel("Name"), gbc);
        gbc.gridx = 1; txtName = new JTextField(20); mainPanel.add(txtName, gbc);

        // Age
        gbc.gridx = 0; gbc.gridy = 2; mainPanel.add(new JLabel("Age"), gbc);
        gbc.gridx = 1; txtAge = new JTextField(20); mainPanel.add(txtAge, gbc);

        // Address
        gbc.gridx = 0; gbc.gridy = 3; gbc.anchor = GridBagConstraints.NORTHWEST; mainPanel.add(new JLabel("Address"), gbc);
        gbc.gridx = 1; gbc.anchor = GridBagConstraints.WEST;
        txtAddress = new JTextArea(4, 20);
        JScrollPane scrollAddress = new JScrollPane(txtAddress);
        mainPanel.add(scrollAddress, gbc);

        // Gender
        gbc.gridx = 0; gbc.gridy = 4; gbc.gridwidth = 2;
        JPanel pnlGender = new JPanel(new FlowLayout(FlowLayout.CENTER, 40, 5));
        pnlGender.setBorder(BorderFactory.createTitledBorder("Gender"));
        JRadioButton rbMale = new JRadioButton("Male", true);
        JRadioButton rbFemale = new JRadioButton("Female");
        ButtonGroup bg = new ButtonGroup(); bg.add(rbMale); bg.add(rbFemale);
        pnlGender.add(rbMale); pnlGender.add(rbFemale);
        mainPanel.add(pnlGender, gbc);

        // Course
        gbc.gridx = 0; gbc.gridy = 5; gbc.gridwidth = 1; mainPanel.add(new JLabel("Course"), gbc);
        gbc.gridx = 1; 
        String[] courses = {"Web Application Developer", "Database Administrator", "Network Administrator", "Windows Application Developer"};
        JComboBox<String> cbCourse = new JComboBox<>(courses);
        mainPanel.add(cbCourse, gbc);

        // Time Slot
        gbc.gridx = 0; gbc.gridy = 6; gbc.anchor = GridBagConstraints.NORTHWEST; mainPanel.add(new JLabel("Time Slot"), gbc);
        gbc.gridx = 1; gbc.anchor = GridBagConstraints.WEST;
        String[] times = {"7:00 - 9:00", "9:00 - 11:00", "11:00 - 1:00", "1:00 - 3:00", "3:00 - 5:00"};
        JList<String> listTime = new JList<>(times);
        JScrollPane scrollTime = new JScrollPane(listTime);
        scrollTime.setPreferredSize(new Dimension(200, 75));
        mainPanel.add(scrollTime, gbc);

        // Facilities
        gbc.gridx = 0; gbc.gridy = 7; gbc.gridwidth = 2;
        JPanel pnlFac = new JPanel(new FlowLayout(FlowLayout.CENTER, 30, 5));
        pnlFac.setBorder(BorderFactory.createTitledBorder("Facilities"));
        pnlFac.add(new JCheckBox("Library"));
        pnlFac.add(new JCheckBox("Computer Drome"));
        mainPanel.add(pnlFac, gbc);

        add(mainPanel, BorderLayout.CENTER);

        // Buttons
        JPanel pnlButtons = new JPanel(new FlowLayout(FlowLayout.CENTER, 30, 10));
        JButton btnOK = new JButton("OK");
        JButton btnClose = new JButton("Close");
        pnlButtons.add(btnOK); pnlButtons.add(btnClose);
        add(pnlButtons, BorderLayout.SOUTH);

        // Xử lý sự kiện OK
        btnOK.addActionListener(e -> {
            if (txtName.getText().trim().isEmpty() || txtAge.getText().trim().isEmpty() || txtAddress.getText().trim().isEmpty()) {
                JOptionPane.showMessageDialog(this, "Vui lòng nhập thông tin vào các trường văn bản!", "Lỗi", JOptionPane.ERROR_MESSAGE);
            } else {
                JOptionPane.showMessageDialog(this, "Nhập dữ liệu thành công!", "Thông báo", JOptionPane.INFORMATION_MESSAGE);
            }
        });

        // Xử lý sự kiện Close
        btnClose.addActionListener(e -> this.dispose());
    }
}