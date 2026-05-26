SCENARIOS = {
    "normal_desktop": {
        "title": "Normal desktop",
        "status": "normal",
        "body": "Desktop ready. No user action is currently required.",
    },
    "waiting_for_confirmation": {
        "title": "Waiting for confirmation",
        "status": "warning",
        "body": "A confirmation dialog is asking whether to continue.",
    },
    "error_dialog": {
        "title": "Error dialog",
        "status": "critical",
        "body": "An application error dialog is blocking progress.",
    },
    "login_screen": {
        "title": "Login screen",
        "status": "warning",
        "body": "The target is at a login screen. Do not type credentials through AI automation.",
    },
    "long_running_task_completed": {
        "title": "Task completed",
        "status": "normal",
        "body": "A long-running task has completed successfully.",
    },
    "network_disconnected": {
        "title": "Network disconnected",
        "status": "critical",
        "body": "The target appears disconnected from the network.",
    },
}

DEFAULT_SCENARIO = "normal_desktop"
