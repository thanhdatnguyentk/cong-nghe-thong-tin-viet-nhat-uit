import torch

def check_gpu_available():
    """
    Checks if a GPU is available for PyTorch.

    Returns:
        bool: True if a GPU is available, False otherwise.
    """
    return torch.cuda.is_available()
def get_gpu_info():
    """
    Checks if a GPU is available for PyTorch and returns detailed information.

    Returns:
        str: A string describing the GPU availability and details if present.
    """
    if torch.cuda.is_available():
        gpu_count = torch.cuda.device_count()
        info = f"GPU is available. Found {gpu_count} GPU(s):\n"
        for i in range(gpu_count):
            info += f"  Device {i}: {torch.cuda.get_device_name(i)}\n"
        return info
    else:
        return "GPU is not available."


if __name__ == "__main__":
    print(check_gpu_available())
    print(get_gpu_info())   
