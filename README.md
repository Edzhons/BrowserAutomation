# 🎬 Netflix Task Automation Bot

This Python-based bot automates the process of accepting tasks from the Netflix Studios Content Localization platform. With built-in screen detection, OTP handling, Discord-triggered fast-click mode, Telegram notifications, and time-based scheduling, it's a powerful automation solution for your daily workflow.

> **⚠️ Disclaimer:** This tool is intended for educational or authorized automation purposes only. Use responsibly and in accordance with platform terms of service.

---

## 📸 Features

### ✅ **Auto-login with Email/Password & OTP Handling**
- Secure login system utilizing both your credentials and One-Time Password (OTP) to bypass login barriers.
- **Supports email-based and token-based login mechanisms**.

### 🕒 **Time-based Execution with Smart Priority Intervals**
- Schedule tasks with **time intervals** to execute based on priority.
- **Timezones** are automatically detected and adjusted to ensure timely task execution across regions.
- Supports **advanced scheduling** with **cron-like intervals** and **delays** for increased control.

### 🔁 **Continuous Monitoring for New Tasks**
- Automatically checks for new tasks on Netflix's Content Localization platform at user-defined intervals.
- **Background operation** ensures the bot runs 24/7 without manual supervision.

### 🖱️ **Intelligent Screen Detection with PyAutoGUI**
- Utilizes **PyAutoGUI** for pixel-based screen detection to recognize task elements like buttons, dropdowns, and text fields.
- Ensures **high accuracy** in detecting the appropriate UI elements even in a dynamic environment.

### 💬 **Fast-click Mode Triggered by Discord UI Updates**
- Connect the bot to a **Discord server**.
- The bot listens for specific Discord triggers (e.g., commands or messages).
- When the specified condition is met, it activates the **fast-click mode** for faster task completion, bypassing slower, manual inputs.

### 📷 **Task Snapshots Sent via Telegram**
- Sends **real-time screenshots** of the bot’s progress or completed tasks via **Telegram** to a predefined chat group.
- Enables easy **task tracking** from a remote location without needing to monitor the bot manually.

### 🧠 **Human-like Behavior via Randomization and Easing Functions**
- Mimics **human interaction** by introducing random time delays between actions and random movement patterns during UI interactions.
- Avoids detection by incorporating easing functions for smooth mouse movements and clicks.

### 🖥️ **Minimal GUI Interface (Start, Stop, Load Config)**
- Simple **graphical user interface (GUI)** that allows easy control of the bot’s functionality.
- Options to **start**, **stop**, and **load custom configuration** files.
- Clean, easy-to-navigate interface for **non-technical users**.

### 📝 **Logs and Runtime Timer Included**
- **Real-time logging** of all actions, errors, and events for transparency.
- Built-in **runtime timer** to track the total time the bot has been running.
- Logs are easily accessible for **debugging** and **error tracking**.

---

## 🌍 **Timezone Handling**
- **Automatic timezone detection** ensures that the bot is aware of your local time, adjusting all task scheduling accordingly.
- Tasks will be executed based on your local timezone, making it seamless for international use.
- **Timezone conversion** for users who need to schedule tasks in different regions.

### 🎮 **Discord Integration**
- The bot is connected to your **Discord server** to monitor channel activity for specific commands.
- **Fast-click mode** can be triggered directly from a Discord message, enabling quicker task execution.
- The bot responds with status updates and task progress directly in Discord channels, keeping users informed without needing to open the bot interface.

### 🚨 **Error Handling & Notifications**
- Real-time error notifications sent via **Telegram** to ensure you're always aware of any issues or failures.
- **Retries and fallbacks** ensure the bot continues executing even if a particular task fails.
- The bot can notify you of successful task completions and any necessary user interventions.

### 💻 **Cross-Platform Support**
- Fully supports both **Windows** and **Linux** operating systems.
- No additional dependencies for operating system-specific configurations.

---

## 🔧 Installation

To get started with the bot, follow these steps:

1. **Clone the repository**:  
   `git clone https://github.com/your-repo/netflix-task-automation.git`

2. **Navigate to the project directory**:  
   `cd netflix-task-automation`

3. **Install the required packages**:  
   `pip install -r requirements.txt`

4. **Run the bot**:  
   `python bot.py`

---

## 🧑‍💻 Usage

1. **Configuration**:  
   Edit the `arguments.txt` file to include your **Netflix account credentials**, **Discord bot token**, and **Telegram chat ID** for notifications.
   
2. **Start the bot**:  
   Launch the bot from the command line or use the GUI interface to start the automation.

3. **Monitor progress**:  
   Watch the bot perform tasks in real-time, or check the **logs** and **Telegram snapshots** for status updates.

4. **Control via Discord**:  
   Trigger fast-click mode or request task updates directly from your Discord server.

---

## ⚙️ **Customization & Advanced Settings**

- **Advanced Task Scheduling**: Customize task intervals, specify working hours, and control breaks using the built-in time scheduler.
- **Custom Task Actions**: Define actions for specific task types (e.g., task approvals, video uploads, etc.).
- **Error Handling**: Customize how errors are logged or handled based on task severity.

---
