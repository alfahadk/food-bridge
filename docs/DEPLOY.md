# Put Food Bridge online permanently (free)

After these steps, Food Bridge has a fixed link like **https://foodbridge-coimbatore.streamlit.app** that works on any device, at any time, without Colab, and keeps its data.

You need three free accounts:

| Service | What it does | Sign up |
|---|---|---|
| **GitHub** | Stores the app's code | https://github.com/signup |
| **TiDB Cloud** | Free MySQL-compatible database in the cloud | https://tidbcloud.com |
| **Streamlit Community Cloud** | Runs the app and gives it a public link | https://share.streamlit.io (sign in with GitHub) |

---

## Step 1: Create the cloud database (TiDB Cloud, about 5 minutes)

1. Sign up at **tidbcloud.com** and create a **Starter** (free) cluster. Pick the region closest to India.
2. Open the cluster and click **Connect**.
3. Click **Generate Password** (or **Reset Password**) and **copy the password now**. It's shown only once.
4. On the same screen, note these values:
   - **Host** (looks like `gateway01.ap-southeast-1.prod.aws.tidbcloud.com`)
   - **Port** (usually `4000`)
   - **User** (looks like `2abc123XYZ.root`)
5. Open the **SQL Editor** in TiDB Cloud and run:

   ```sql
   CREATE DATABASE IF NOT EXISTS foodbridge;
   ```

The app creates its `listings` and `requests` tables by itself the first time it runs.

## Step 2: Have the code on GitHub

This repository already holds everything Streamlit needs: `app.py`, `requirements.txt` and `.streamlit/config.toml`. If you're deploying from your own copy, fork this repository or push it to your GitHub account.

> Never commit a file containing your database password. The password goes into Streamlit's **Secrets** box in Step 3 (template: `.streamlit/secrets.toml.example`).

## Step 3: Deploy on Streamlit Community Cloud (about 5 minutes)

1. Go to **share.streamlit.io** and sign in with GitHub.
2. Click **Create app** → **Yup, I have an app**.
3. Fill in:
   - **Repository:** `<your-github-username>/food-bridge`
   - **Branch:** `main`
   - **Main file path:** `app.py`
   - **App URL:** choose a name, e.g. `foodbridge-coimbatore`
4. Open **Advanced settings**, and paste this into **Secrets**, using your values from Step 1:

   ```toml
   MYSQL_HOST = "gateway01.ap-southeast-1.prod.aws.tidbcloud.com"
   MYSQL_PORT = "4000"
   MYSQL_USER = "2abc123XYZ.root"
   MYSQL_PASSWORD = "paste-your-tidb-password-here"
   MYSQL_DATABASE = "foodbridge"
   MYSQL_SSL = "true"
   ```

5. Click **Deploy**. The first start takes a few minutes.
6. Open your new link and click **➕ Load demo data** in the sidebar.

That's it: put this link on the Live demo slide. It stays the same.

---

## Good to know

- **Sleeping apps:** Streamlit may put an app to sleep after a long time without visitors. If you see a "This app has gone to sleep" page, click the wake-up button and it starts again within about a minute. Your data stays safe in TiDB. Open the link once before your presentation.
- **Updating the app:** edit `app.py` on GitHub (or upload a new copy). Streamlit redeploys automatically.
- **Changing the password:** App → **Settings** → **Secrets** on share.streamlit.io.
- **Free limits:** the free plans are for small projects and demos, which suits a college prototype. Check each service's pricing page for current limits.

## If something goes wrong

| What you see | Fix |
|---|---|
| "Can't connect to the MySQL database (Access denied…)" | The user or password in Secrets is wrong. Copy them again from TiDB **Connect**. |
| "Can't connect… (Unknown database 'foodbridge')" | Run `CREATE DATABASE foodbridge;` in the TiDB SQL Editor (Step 1, item 5). |
| Errors mentioning SSL or certificates | Make sure `MYSQL_SSL = "true"` is in Secrets. |
| "ModuleNotFoundError" | Check that `requirements.txt` is in the repository next to `app.py`. |
| The colours look different | Make sure the `.streamlit` folder with `config.toml` is in the repository. |
