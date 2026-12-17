# Firebase 設定（讓不同手機真的同步）

暖窩有兩種模式：
- **本機示範**：不帶 `?home=` 時使用。資料只存在這個瀏覽器，同一台電腦的分頁之間會同步。老師試玩和展覽用這個模式。
- **雲端同步**：網址帶 `?home=家的代碼` 時使用。資料存在 Firebase Firestore，全家的手機看到同一份資料。

## 1. 建立專案（約 5 分鐘）
1. 到 console.firebase.google.com，按「建立專案」，名稱填 `warmnest`。Google Analytics 可以關掉。
2. 左側選單 **建構（Build）→ Firestore Database → 建立資料庫**：
   - 位置選 `asia-east1`（台灣）
   - 選 **以正式版模式啟動（production mode）**
3. 到 Firestore 的 **規則（Rules）** 分頁，整段換成下面的規則，按「發布」。
4. 左上角 ⚙️ **專案設定 → 一般 → 你的應用程式**，按網頁圖示 `</>`：
   - 暱稱填 `warmnest-web`，不用勾 Hosting，按「註冊應用程式」
   - 畫面上會出現 `const firebaseConfig = { ... }`，把大括號裡的內容複製下來

`firebaseConfig` 不是密碼，每個 Firebase 網頁本來就會公開這些值。真正保護資料的是下面的規則。

## 2. 安全規則

```
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    // 只能讀寫「家」的文件；家的代碼至少 20 個字，別人猜不到
    match /families/{homeId} {
      allow read: if homeId.size() >= 20;
      allow create, update: if homeId.size() >= 20
        && request.resource.data.keys().hasOnly(['events', 'dining', 'paused', 'quiz', 'aiQuiz', 'ai']);
      allow delete: if false;
    }
  }
}
```

**這些規則的限制**（寫進反思）：暖窩沒有登入功能，所以拿到邀請連結的人都能讀寫這個家的資料。這是為了讓長輩不用註冊帳號所做的取捨。資料只有「吃飽了、到家了」這類抽象狀態，沒有位置、照片或對話，就算外流風險也很低。如果要正式上線，應該加上 Firebase Authentication。

## 3. 開始使用
1. 把 `firebaseConfig` 貼進 `index.html` 的 `FIREBASE_CONFIG`。
2. 打開暖窩網頁 → 右上角 ⚙️ →「☁️ 家庭同步」→ **建立我們家**。
3. 按 **複製邀請連結**，用 LINE 傳給家人。家人打開後選自己的身分就能開始用。這個連結會記在家人的手機上，下次直接打開網頁就好。
