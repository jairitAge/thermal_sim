import os
import json
import shutil
import subprocess

# ====== 配置 ======
TEMP_LIMIT = 70     # 温度阈值 (°C)
MAX_ITERS = 10         # 最大迭代次数
PTRACE_FILE = "gcc.ptrace"
STEADY_FILE = "steady.out"

# ====== 函数 ======
def analyze_with_gpt():
    """调用已有的 analyze_hotspot.py，返回 JSON 结果"""
    result = subprocess.run(
        ["python", "analyze_hotspot.py"],
        capture_output=True,
        text=True
    )
    # 找到最后一个 JSON 块
    lines = result.stdout.splitlines()
    json_str = None
    for line in lines:
        if line.strip().startswith("{") and line.strip().endswith("}"):
            json_str = line
    if not json_str:
        raise ValueError("未找到 JSON 输出，请检查 analyze_hotspot.py")
    return json.loads(json_str)


def reduce_power(ptrace_file, module_name, factor=0.8, iter_num=1):
    """降低指定模块功耗，生成新的 .ptrace 文件"""
    new_file = f"gcc_iter{iter_num}.ptrace"

    with open(ptrace_file, "r") as f:
        lines = f.readlines()
        header = lines[0].strip().split()
        values = list(map(float, lines[1].strip().split()))

        if module_name in header:
            idx = header.index(module_name)
            old_val = values[idx]
            values[idx] = old_val * factor
            print(f"⚡ Iter {iter_num}: {module_name} 功耗 {old_val:.2f} -> {values[idx]:.2f}")

        new_lines = []
        new_lines.append(" ".join(header) + "\n")
        new_lines.append(" ".join(str(v) for v in values) + "\n")

    with open(new_file, "w") as f:
        f.writelines(new_lines)

    return new_file


def run_hotspot(ptrace_file):
    """运行 HotSpot"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    hotspot_path = os.path.abspath(os.path.join(script_dir, "../../hotspot"))
    config = os.path.join(script_dir, "example.config")
    flp = os.path.join(script_dir, "ev6.flp")
    cmd = f"{hotspot_path} -c {config} -f {flp} -p {ptrace_file} -steady_file {STEADY_FILE}"
    os.system(cmd)

# ====== 主循环 ======
if __name__ == "__main__":
    # 第一步：用初始功耗文件跑一次 HotSpot
    print("🏁 运行初始 HotSpot 仿真...")
    run_hotspot(PTRACE_FILE)

    # 保存初始文件
    shutil.copy(PTRACE_FILE, "gcc_iter0.ptrace")
    current_ptrace = "gcc_iter0.ptrace"

    for i in range(1, MAX_ITERS+1):
        print(f"\n===== Iteration {i} =====")

        analysis = analyze_with_gpt()
        print(json.dumps(analysis, indent=2))

        if not analysis["exceeds_limit"]:
            print("✅ 温度达标，优化结束！")
            break

        # 修改功耗
        current_ptrace = reduce_power(current_ptrace, analysis["hottest_module"], factor=0.8, iter_num=i)

        # 运行 HotSpot
        run_hotspot(current_ptrace)
    else:
        print("⚠️ 达到最大迭代次数，仍未达标。")