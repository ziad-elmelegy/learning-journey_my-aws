import subprocess
import sys
from pathlib import Path
from datetime import datetime
import termcolor

class DevOpsAutomation:
    def __init__(self):
        self.repo_dir = Path("mnt/d/my_github/python-scripts")
        self.project_dir = self.repo_dir / "devops-practice"
        self.repo_dir.mkdir(parents=True, exist_ok=True)
        self.report_data = {}
    
    def run_command(self, command, description=""):
        if description:
            print(f"→ {description}...".center(60))
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            if description:
                print(termcolor.colored(description, color="yellow")," - ", termcolor.colored("SUCCESS", color="green"))
            return result.stdout
        else:
            if description:
                print(termcolor.colored(description, color="yellow"), " - ", termcolor.colored("FAILED", color="red"))
                print(termcolor.colored("Error: ", color="red"), result.stderr)
            return None
    
    def system_check(self):
        print("\n")
        print(" SYSTEM CHECK ".center(60, "#"))
        data = {}

        device = self.run_command(f"uname -a", "Checking Disk Usage")
        if device:
            lines = device.strip().split()
            print(f"OS: {lines[0]}")
            print(f"device: {lines[1]}")
            data["OS"] = lines[0]
            data["device"] = lines[1]

        disk_usage = self.run_command(f"df -h /", "Checking Disk Usage")
        if disk_usage:
            lines = disk_usage.strip().split("\n")
            if len(lines) > 1:
                keys = lines[0].split()[1:5]
                values = lines[1].split()[1:5]
                disk_infos = []
                for key, value in zip(keys, values):
                    disk_infos.append(f"{key:5}: {value}")
                print("\n".join(disk_infos))
                data["disk"] = "\n".join(disk_infos)

        memory = self.run_command(f"free -h", "Checking memory")
        if memory:
            lines = memory.strip().split("\n")
            if len(lines) > 1:
                keys = lines[0].strip().split()[0:3]
                values = lines[1].strip().split()[1:4]
                memory_infos = []
                for key, value in zip(keys, values):
                    memory_infos.append(f"{key:6}: {value}")
                print("\n".join(memory_infos))
                data["memory"] = "\n".join(memory_infos)

        services = ["nginx", "docker"]
        for service in services:
            output = self.run_command(f"systemctl is-active {service}", f"Checking {service}")
            if output and output.strip() == "active":
                print(f"{service}: ✅ Running")
            else:
                print(f"{service}: ❌ Not running")
        self.report_data = data
        return data
        
    def create_backup(self):
        print("\n")
        print(" CREATING BACKUP ".center(60, "#"))
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = Path("mnt/d/my_github/python-scripts/backups")
        backup_dir.mkdir(parents=True, exist_ok=True)
        backup_file = backup_dir / f"backup_file-{timestamp}.tar.gz"
        result = self.run_command(f"tar -czf '{backup_file}' '{self.project_dir}'", f"creating backup: {backup_file.name}")
        if result:
            size_result = self.run_command(f"du -sh '{backup_file}'", "displaying backup file size")
            if size_result:
                print(f"backup file size is: {size_result.split()[0]}")
    
    def clean_logs(self):
        print("\n")
        print(" LOG CLEANUP ".center(60, "#"))
        logs_dir = self.project_dir / 'logs'
        if logs_dir.exists():
            log = self.run_command(f"find '{logs_dir}' -name '*.log' -mtime +7", "Searching for old logs (>7 days)")
            if log and log.strip():
                files = [f for f in log.strip().split("\n")if f.strip()]
                print(f"{len(files)} old log files were found")
                for i, file in enumerate(files, 1):
                    print(f"{i}- {file}")
                self.run_command(f"find '{logs_dir}' -name '*.log' -mtime +7", "Deleting old logs (>7 days)")
                print(termcolor.colored(f"{len(files)} old log files were deleted successfully", color='green'))
            else:
                print(termcolor.colored("No old log files found. Nothing to delete.", color='red'))
        else:
            print(termcolor.colored("Logs directory not found:", color="red"), logs_dir)
    
    def git_sync(self):
        print("\n")
        print(" GIT SYNC ".center(60, "#"))
        git_dir = self.repo_dir / ".git"
        if git_dir.exists():
            print("Git already initialized for", self.repo_dir)
        else:
            print("Initializing git repository in", self.repo_dir)
            self.run_command(f"git -C '{self.repo_dir}' init", "GIT INIT")

        gi = self.repo_dir / ".gitignore"
        content = "\n".join(["backups/", "*.tar.gz", "__pycache__/", "*.pyc", "venv/", ".env", "node_modules/", ""])
        if not gi.exists():
            with open(gi, "a") as f:
                f.write(content)
            print(".gitignore created")

        status = self.run_command(f"git -C '{self.repo_dir}' status --short", "Checking git status")
        if status and status.strip():
            print("Modified files:")
            print(termcolor.colored(status, color="red"))

            add = self.run_command(f"git -C '{self.repo_dir}' add . ", "Staging changes")
            if add is None:
                print(termcolor.colored("Git Add Failed", color="red"))
            else:
                print(termcolor.colored("Added Successfully", color="green"))

            message = f"Auto commit - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}" 
            commit = self.run_command(f"git -C '{self.repo_dir}' commit -m '{message}'", "Committing changes")
            if commit is None:
                print(termcolor.colored("Commit failed!", color="red"))
            else:
                print(termcolor.colored("Committed successfully", color="green"))
        else:
            print(termcolor.colored("No changes to commit", color="red"))
            
    def generate_report(self):
        print("\n")
        print(" SYSTEM REPORT ".center(60, "#"))
        data = self.report_data
        report_file = self.project_dir / f"report_{datetime.now().strftime('%Y%m%d')}.txt"
        with open(report_file, 'w') as f:
            f.write("DevOps Automation Report\n")
            f.write(f"Generated: {datetime.now()}\n")
            f.write("=" * 60 + "\n\n")
        data = self.report_data
        report_file = self.project_dir / f"report_{datetime.now().strftime('%Y%m%d')}.txt"

        with open(report_file, 'w') as f:
            f.write("DevOps Automation Report\n")
            f.write(f"Generated: {datetime.now()}\n")
            f.write("=" * 60 + "\n\n")
            for key, value in data.items():
                f.write(f"{key.upper()}:\n") 
                f.write(f"{value}\n")       
                f.write("\n")  

        print(f"Report saved: {report_file}")
    
    def run_all(self):
        print(" DEVOPS AUTOMATION TOOL ".center(60, "#"))
        self.system_check()
        self.create_backup()
        self.clean_logs()
        self.git_sync()
        self.generate_report()
        print(" ✅ ALL TASKS COMPLETED! ".center(60, "#"))

def main():
    automation = DevOpsAutomation()
    if len(sys.argv) > 1:
        task = sys.argv[1]
        if task == "check":
            automation.system_check()
        elif task == "backup":
            automation.create_backup()
        elif task == "clean":
            automation.clean_logs()
        elif task == "git":
            automation.git_sync()
        elif task == "report":
            automation.generate_report()
        elif task == "all":
            automation.run_all()
        else:
            print("Unknown task!")
            print("Available: check, backup, clean, git, report, all")
    else:
        automation.run_all()

if __name__ == '__main__':
    main()
