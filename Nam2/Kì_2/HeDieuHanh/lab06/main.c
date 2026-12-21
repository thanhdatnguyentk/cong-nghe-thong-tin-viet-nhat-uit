#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/wait.h>
#include <fcntl.h>
#include <signal.h>


#define MAX_LINE 1024
#define HISTORY_FILE "history.txt"
pid_t child_pid = -1;  // PID của tiến trình con
void save_to_history(const char *command) {
    FILE *fp = fopen(HISTORY_FILE, "a");
    if (fp != NULL) {
        fprintf(fp, "%s\n", command);
        fclose(fp);
    }
}


void show_history() {
    FILE *fp = fopen(HISTORY_FILE, "r");
    if (fp == NULL) {
        printf("Chưa có lịch sử lệnh!!\n");
        return;
    }
    char line[MAX_LINE];
    int count = 1;
    while (fgets(line, sizeof(line), fp)) {
        printf("%2d: %s", count++, line);
    }
    fclose(fp);
}


void clear_hist() {
    FILE *fp = fopen(HISTORY_FILE, "w");
    if (fp != NULL) {
        fclose(fp);
        printf("Đã xóa lịch sử lệnh.\n");
    } else {
        printf("Lỗi khi xóa lịch sử lệnh.\n");
    }
}


// Hàm tách command thành args
void parse_command(char *cmd, char **args) {
    int i = 0;
    char *token = strtok(cmd, " ");
    while (token != NULL && i < 99) {
        args[i++] = token;
        token = strtok(NULL, " ");
    }
    args[i] = NULL;
}


// Hàm xử lý chuyển hướng trong lệnh
void handle_redirection(char *cmd, char **args, char **in_file, char **out_file, int *append) {
    // Tìm chuyển hướng (cắt chuỗi)
    *in_file = NULL;
    *out_file = NULL;
    *append = 0;


    char *pos;


    // Tìm >> trước
    if ((pos = strstr(cmd, ">>")) != NULL) {
        *pos = '\0';
        *append = 1;
        *out_file = strtok(pos + 2, " \t");
    } else if ((pos = strchr(cmd, '>')) != NULL) {
        *pos = '\0';
        *out_file = strtok(pos + 1, " \t");
    }


    if ((pos = strchr(cmd, '<')) != NULL) {
        *pos = '\0';
        *in_file = strtok(pos + 1, " \t");
    }


    // Tách thành args sau khi đã cắt chuyển hướng
    parse_command(cmd, args);
}


void execute_command(char *cmd) {
    char *args[100];
    char *in_file = NULL, *out_file = NULL;
    int append = 0;


    char *cmd_copy = strdup(cmd);
    if (!cmd_copy) {
        perror("strdup failed");
        return;
    }


    handle_redirection(cmd_copy, args, &in_file, &out_file, &append);


    pid_t pid = fork();
    if (pid == 0) {
        signal(SIGINT, SIG_DFL);  // Cho phép Ctrl+C trong tiến trình con


        // Chuyển hướng đầu vào
        if (in_file != NULL) {
            int fd = open(in_file, O_RDONLY);
            if (fd < 0) {
                perror("Không mở được file đọc");
                exit(1);
            }
            dup2(fd, STDIN_FILENO);
            close(fd);
        }


        // Chuyển hướng đầu ra
        if (out_file != NULL) {
            int fd = (append)
                     ? open(out_file, O_WRONLY | O_CREAT | O_APPEND, 0644)
                     : open(out_file, O_WRONLY | O_CREAT | O_TRUNC, 0644);
            if (fd < 0) {
                perror("Không mở được file ghi");
                exit(1);
            }
            dup2(fd, STDOUT_FILENO);
            close(fd);
        }


        execvp(args[0], args);
        perror("Lỗi khi thực thi lệnh");
        exit(1);
    } else if (pid > 0) {
        child_pid = pid; // Ghi lại PID để xử lý Ctrl+C
        wait(NULL);
        child_pid = -1;  // Reset sau khi xong
    } else {
        perror("fork thất bại");
    }


    free(cmd_copy);
}




void execute_pipe(char *cmd1, char *cmd2) {
    char *args1[100], *args2[100];
    char *in_file1 = NULL, *out_file1 = NULL;
    char *in_file2 = NULL, *out_file2 = NULL;
    int append1 = 0, append2 = 0;


    char *cmd1_copy = strdup(cmd1);
    char *cmd2_copy = strdup(cmd2);
    if (!cmd1_copy || !cmd2_copy) {
        perror("strdup failed");
        free(cmd1_copy);
        free(cmd2_copy);
        return;
    }


    handle_redirection(cmd1_copy, args1, &in_file1, &out_file1, &append1);
    handle_redirection(cmd2_copy, args2, &in_file2, &out_file2, &append2);


    int fd[2];
    if (pipe(fd) == -1) {
        perror("pipe thất bại");
        free(cmd1_copy);
        free(cmd2_copy);
        return;
    }


    pid_t pid1 = fork();
    if (pid1 == 0) {
        // Lệnh 1: đầu ra chuyển vào pipe
        if (in_file1 != NULL) {
            int fdin = open(in_file1, O_RDONLY);
            if (fdin < 0) {
                perror("Không mở file đầu vào lệnh 1");
                exit(1);
            }
            dup2(fdin, STDIN_FILENO);
            close(fdin);
        }


        dup2(fd[1], STDOUT_FILENO);
        close(fd[0]);
        close(fd[1]);


        if (out_file1 != NULL) {
            // Nếu lệnh 1 có chuyển hướng đầu ra riêng (thường ít dùng cùng pipe)
            int fdout;
            if (append1)
           fdout = open(out_file1, O_WRONLY | O_CREAT | O_APPEND, 0644);
            else
           fdout = open(out_file1, O_WRONLY | O_CREAT | O_TRUNC, 0644);
            if (fdout < 0) {
                perror("Không mở file ghi lệnh 1");
                exit(1);
            }
            dup2(fdout, STDOUT_FILENO);
            close(fdout);
        }


        execvp(args1[0], args1);
        perror("Lỗi exec lệnh 1");
        exit(1);
    }


    pid_t pid2 = fork();
    if (pid2 == 0) {
        // Lệnh 2: đầu vào từ pipe
        if (out_file2 != NULL) {
            int fdout;
            if (append2)
            fdout = open(out_file2, O_WRONLY | O_CREAT | O_APPEND, 0644);
            else
             fdout = open(out_file2, O_WRONLY | O_CREAT | O_TRUNC, 0644);
            if (fdout < 0) {
                perror("Không mở file ghi lệnh 2");
                exit(1);
            }
            dup2(fdout, STDOUT_FILENO);
            close(fdout);
        }


        dup2(fd[0], STDIN_FILENO);
        close(fd[1]);
        close(fd[0]);


        if (in_file2 != NULL) {
            int fdin = open(in_file2, O_RDONLY);
            if (fdin < 0) {
                perror("Không mở file đầu vào lệnh 2");
                exit(1);
            }
            dup2(fdin, STDIN_FILENO);
            close(fdin);
        }


        execvp(args2[0], args2);
        perror("Lỗi exec lệnh 2");
        exit(1);
    }


    close(fd[0]);
    close(fd[1]);


    waitpid(pid1, NULL, 0);
    waitpid(pid2, NULL, 0);


    free(cmd1_copy);
    free(cmd2_copy);
}
void handle_sigint(int sig) {
    if (child_pid > 0) {
        kill(child_pid, SIGINT); // Gửi tín hiệu SIGINT đến tiến trình con
    }
    printf("\n"); // Xuống dòng để hiển thị lại prompt
}


int main() {
    char input[MAX_LINE];
    int should_run = 1;
    signal(SIGINT, handle_sigint);
    while (should_run) {
        printf("\nit007sh> ");
        fflush(stdout);


        if (fgets(input, sizeof(input), stdin) == NULL)
            continue;


        input[strcspn(input, "\n")] = '\0';
        if (strlen(input) == 0)
            continue;


        save_to_history(input);


        if (strcmp(input, "exit") == 0) {
            clear_hist();
            break;
        }


        if (strcmp(input, "HF") == 0) {
            show_history();
            continue;
        }


        if (strcmp(input, "clearhist") == 0) {
            clear_hist();
            continue;
        }


        // Kiểm tra pipe
        char *pipe_pos = strchr(input, '|');
        if (pipe_pos != NULL) {
            *pipe_pos = '\0';
            char *cmd1 = input;
            char *cmd2 = pipe_pos + 1;
            while (*cmd2 == ' ')
                cmd2++;


            execute_pipe(cmd1, cmd2);
        } else {
            execute_command(input);
        }
    }


    printf("Shell kết thúc\n");
    return 0;
}