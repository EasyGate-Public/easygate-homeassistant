# EasyGate for Home Assistant  - TESTING NON-PRODUCTION!!

Official Home Assistant custom integration for **EasyGate** remote gate controllers.

## Features
* **Easy UI Setup:** Sign in directly inside Home Assistant using your **Phone Number + SMS Code** (generates a permanent API token without logging out your mobile app) or paste an existing **API Token**.
* **Gate Open Buttons:** Creates an **Open** button for each authorized gate (and Relay 2 for dual-relay controllers), automatically disabling the button when a controller is offline.
* **Live Connection Status:** Creates an **Online / Offline** connectivity sensor (`is_listening`) for every gate.

---

## Installation

### Option A: Home Assistant 2026.11 or Newer (Built-in Marketplace)
Starting with Home Assistant 2026.11, HACS is built directly into Home Assistant as **Marketplace**:
1. Open **Marketplace** from the **left sidebar** of Home Assistant *(if not visible, add it under Settings -> Devices & Services -> + Add Integration)*.
   * *Note on GitHub Device Code:* When opening Marketplace/HACS for the first time, Home Assistant asks you to sign in with any free GitHub account and enter an 8-character code. This is a standard HACS/Marketplace requirement to avoid GitHub's strict unauthenticated API rate limits (60 requests/hour). If you do not have a GitHub account, use **Option C** below.
2. Inside **Marketplace**, click the **3 dots (`⋮`)** in the **top-right corner** -> **Custom repositories**.
3. Paste `https://github.com/EasyGate-Public/easygate-homeassistant`, select **Type: Integration**, and click **Add**.
4. Search for **EasyGate** inside **Marketplace**, click **Download**, and **Restart Home Assistant**.

### Option B: Home Assistant 2026.10 or Older (HACS)
1. Make sure [HACS](https://hacs.xyz) is installed and open **HACS** from the **left sidebar** of Home Assistant *(do not go to Settings -> Devices & Services yet)*.
2. Inside **HACS**, click the **3 dots (`⋮`)** in the **top-right corner** -> **Custom repositories**.
3. Paste `https://github.com/EasyGate-Public/easygate-homeassistant`, select **Type: Integration**, and click **Add**.
4. Search for **EasyGate**, click **Download**, and **Restart Home Assistant**.

### Option C: Manual Installation (No GitHub Account Needed)
If you do not have a GitHub account (or prefer not to use Marketplace/HACS):
1. Download the repository ZIP (`https://github.com/EasyGate-Public/easygate-homeassistant/archive/refs/heads/main.zip`) and unzip it.
2. Copy the `custom_components/easygate` folder into your Home Assistant `/config/custom_components/` directory (so `/config/custom_components/easygate/manifest.json` exists).
3. **Restart Home Assistant**.

---

## Connect Your EasyGate Account
After restarting Home Assistant:
1. Go to **Settings -> Devices & Services -> + Add Integration** (bottom-right) -> search for **EasyGate**.
2. Choose **Sign in with Phone Number & SMS Code** (or **Sign in with Existing API Token**).
3. Enter your EasyGate server host, registered Name, and Phone Number, then enter the 6-digit SMS verification code.
4. All authorized gates will appear as devices with an **Open** button and an **Online** status sensor.

---

## Optional CLI Setup & LPR / Camera Webhooks
For YAML `rest_command` setups or connecting LPR controllers (Nets / Provision-ISR) and NVR cameras (LNR):
```bash
curl -fsSL "https://raw.githubusercontent.com/EasyGate-Public/easygate-homeassistant/main/scripts/easygate-ha-setup.sh" -o easygate-ha-setup.sh
chmod +x easygate-ha-setup.sh
./easygate-ha-setup.sh --test
```
Full bilingual guide (English & Hebrew): [EasyGate Setup & LPR/IFTTT Guide](https://easygate-public.github.io/easygate-homeassistant/easygate-lpr-guide.html)

## IFTTT Webhooks Integration
1. Run `scripts/easygate-ha-setup.sh` to copy your username, API token, and `[ONLINE]` `device_id`.
2. In **IFTTT**, choose **Webhooks -> Make a web request** as your **Then That** action.
3. Set **Method** to `GET` (or `POST`) and **URL** to:
   `https://gates.crea-cell.com/api/device/YOUR_DEVICE_ID/open?user=YOUR_USERNAME&token=YOUR_API_TOKEN`

---

<div dir="rtl" align="right">

# EasyGate עבור Home Assistant

תוסף רשמי לחיבור בקרי שערים של **EasyGate** אל מערכת **Home Assistant**.

## תכונות עיקריות
* **הגדרה קלה בממשק:** התחברות ישירה מתוך Home Assistant באמצעות **מספר טלפון וקוד SMS** (מפיק טוקן קבוע מבלי לנתק את האפליקציה בנייד) או הזנת **API Token** קיים.
* **כפתורי פתיחת שער:** יצירה אוטומטית של כפתור פתיחה לכל שער מורשה (כולל ממסר 2 בבקרים דו-ממסריים) והשבתת הכפתור כאשר הבקר מנותק.
* **חיווי חיבור בזמן אמת:** חיישן סטטוס מחובר/מנותק (`Online` / `Offline`) לכל שער.

---

## התקנה

### אפשרות א׳: Home Assistant גרסה 2026.11 ומעלה (Marketplace מובנה)
החל מגרסה 2026.11, חנות התוספים HACS מובנית בתוך Home Assistant תחת השם **Marketplace**:
1. פתחו את **Marketplace** מתוך **התפריט הראשי** של Home Assistant *(אם אינו מופיע, הוסיפו אותו דרך Settings -> Devices & Services -> + Add Integration)*.
   * *הערה לגבי קוד אימות של GitHub:* בהפעלה ראשונה של Marketplace/HACS, המערכת מבקשת להתחבר לכל חשבון GitHub חינמי ולהזין קוד בן 8 תווים. זוהי דרישה מובנית של HACS/Marketplace כדי למנוע חסימת בקשות מול שרתי GitHub (המוגבלות ל-60 בקשות בשעה ללא התחברות). אם אין לכם חשבון GitHub, השתמשו ב**אפשרות ג׳** למטה.
2. בתוך **Marketplace**, לחצו על **3 הנקודות (`⋮`) בפינה העליונה** -> **Custom repositories**.
3. הדביקו את הכתובת `https://github.com/EasyGate-Public/easygate-homeassistant`, בחרו בקטגוריה **Integration** ולחצו **Add**.
4. חפשו **EasyGate** בתוך **Marketplace**, לחצו **Download** והפעילו מחדש את **Home Assistant**.

### אפשרות ב׳: Home Assistant גרסה 2026.10 ומטה (HACS)
1. ודאו ש-[HACS](https://hacs.xyz) מותקן ופתחו את **HACS** מתוך **התפריט הראשי** של Home Assistant *(אל תיכנסו עדיין ל-Settings -> Devices & Services)*.
2. בתוך **HACS**, לחצו על **3 הנקודות (`⋮`) בפינה העליונה** -> **Custom repositories**.
3. הדביקו את הכתובת `https://github.com/EasyGate-Public/easygate-homeassistant`, בחרו בקטגוריה **Integration** ולחצו **Add**.
4. חפשו **EasyGate**, לחצו **Download** והפעילו מחדש את **Home Assistant**.

### אפשרות ג׳: התקנה ידנית (ללא צורך בחשבון GitHub)
אם אין לכם חשבון GitHub (או שאינכם מעוניינים להשתמש ב-Marketplace/HACS):
1. הורידו את קובץ ה-ZIP של המאגר (`https://github.com/EasyGate-Public/easygate-homeassistant/archive/refs/heads/main.zip`) וחלצו אותו.
2. העתיקו את התיקייה `custom_components/easygate` אל תיקיית `/config/custom_components/` ב-Home Assistant (כך שיתקבל הנתיב `/config/custom_components/easygate/manifest.json`).
3. **הפעילו מחדש את Home Assistant**.

---

## חיבור חשבון ה-EasyGate שלכם
לאחר הפעלה מחדש של Home Assistant:
1. היכנסו אל **Settings -> Devices & Services -> + Add Integration** (למטה) -> חפשו **EasyGate**.
2. בחרו ב-**Sign in with Phone Number & SMS Code** (או **Sign in with Existing API Token**).
3. הזינו את כתובת השרת, השם ומספר הטלפון הרשומים, ולאחר מכן הזינו את קוד האימות בן 6 הספרות שיישלח ב-SMS.
4. כל השערים המורשים יופיעו כמכשירים עם כפתור **Open** וחיישן חיבור **Online**.

---

## סקריפט עזר לטרמינל ומצלמות LPR
להפקת טוקן דרך שורת הפקודה (עבור מצלמות LPR / NVR או הגדרת YAML):
```bash
curl -fsSL "https://raw.githubusercontent.com/EasyGate-Public/easygate-homeassistant/main/scripts/easygate-ha-setup.sh" -o easygate-ha-setup.sh
chmod +x easygate-ha-setup.sh
./easygate-ha-setup.sh --test
```
מדריך מלא באנגלית ובעברית: [מדריך התקנה וחיבור מצלמות LPR / IFTTT](https://easygate-public.github.io/easygate-homeassistant/easygate-lpr-guide.html)

## חיבור אל IFTTT
1. הריצו את `scripts/easygate-ha-setup.sh` לקבלת שם המשתמש, הטוקן ומזהה השער (`device_id`).
2. ב-**IFTTT**, בחרו בפעולה **Webhooks -> Make a web request**.
3. הגדירו **Method** ל-`GET` (או `POST`) והזינו את כתובת ה-URL עם פרמטרי `user` ו-`token`.

</div>
