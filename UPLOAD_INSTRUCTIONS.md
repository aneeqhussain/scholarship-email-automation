# How to Upload to GitHub 🚀

Since the `git` command wasn't found in your text editor's terminal, you can use one of these methods to upload your code.

## Option 1: Web Interface (Easiest)
1.  Log in to [GitHub](https://github.com).
2.  Click the **+** icon (top right) -> **New repository**.
3.  Repository Name: `scholarship-email-automation`.
4.  Click **Create repository**.
5.  Look for the link: *...or create a new repository on the command line*. **Ignore that**.
6.  Look for the link: *...or upload an existing file*. **Click that link**.
7.  Open your folder: `d:\internsgip work\scholarships\scholarship-email-automation`.
8.  Select **all files and folders** inside it.
9.  **Drag and drop** them into the GitHub browser window.
10. Wait for upload, then click **Commit changes**.

## Option 2: Using Git Bash (If Installed)
If you have Git installed on your computer:
1.  Open the **Git Bash** application.
2.  Paste this command to go to your folder:
    ```bash
    cd "d:\internsgip work\scholarships\scholarship-email-automation"
    ```
3.  Run these commands one by one:
    ```bash
    git init
    git add .
    git commit -m "Initial commit of Scholarship App"
    git branch -M main
    
    # Replace the URL below with your actual new repository URL
    git remote add origin https://github.com/aneeqhussain/scholarship-email-automation.git
    
    git push -u origin main
    ```

## Option 3: GitHub Desktop
1.  Open **GitHub Desktop**.
2.  Go to **File** -> **Add Local Repository**.
3.  Choose the path: `d:\internsgip work\scholarships\scholarship-email-automation`.
4.  Click **Add Repository**.
5.  Click **Publish repository** to push it to your account.
