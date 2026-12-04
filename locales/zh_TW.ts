<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE TS>
<TS version="2.1" language="zh_TW">
<context>
    <name>AcfLogReader</name>
    <message>
        <source>Delete Selected Mods</source>
        <translation>刪除選定的模組</translation>
    </message>
    <message>
        <source>Import ACF Data</source>
        <translation>導入 ACF 數據</translation>
    </message>
    <message>
        <source>Export ACF Data</source>
        <translation>導出 ACF 數據</translation>
    </message>
    <message>
        <source>Export to CSV</source>
        <translation>導出為 CSV</translation>
    </message>
    <message>
        <source>Search:</source>
        <translation>搜尋:</translation>
    </message>
    <message>
        <source>All Searchable Columns</source>
        <translation>所有可搜索列</translation>
    </message>
    <message>
        <source>Searches selected column or all searchable columns if set to &apos;All&apos;</source>
        <translation>搜索選定列或所有可搜索列（如果設置為“全部”）</translation>
    </message>
</context>
<context>
    <name>BaseModsPanel</name>
    <message>
        <source>Deselect all</source>
        <translation>取消全選</translation>
    </message>
    <message>
        <source>Select all</source>
        <translation>選擇全部</translation>
    </message>
    <message>
        <source>Do nothing and exit</source>
        <translation>取消並退出</translation>
    </message>
    <message>
        <source>Name</source>
        <translation>姓名</translation>
    </message>
    <message>
        <source>Author</source>
        <translation>作者</translation>
    </message>
    <message>
        <source>Package ID</source>
        <translation>封裝ID</translation>
    </message>
    <message>
        <source>Published File Id</source>
        <translation>已發佈的文件 ID</translation>
    </message>
    <message>
        <source>Supported Versions</source>
        <translation>支援的版本</translation>
    </message>
    <message>
        <source>Mod Downloaded</source>
        <translation>模組已下載</translation>
    </message>
    <message>
        <source>Updated on Workshop</source>
        <translation>研討會更新</translation>
    </message>
    <message>
        <source>Source</source>
        <translation>來源</translation>
    </message>
    <message>
        <source>Path</source>
        <translation>小路</translation>
    </message>
    <message>
        <source>Workshop Page</source>
        <translation>研討會頁面</translation>
    </message>
    <message>
        <source>Open Page</source>
        <translation>打開頁面</translation>
    </message>
    <message>
        <source>Refresh</source>
        <translation>重新整理</translation>
    </message>
    <message>
        <source>SteamCMD</source>
        <translation>SteamCMD</translation>
    </message>
    <message>
        <source>Download with SteamCMD</source>
        <translation>使用SteamCMD下載</translation>
    </message>
    <message>
        <source>Select</source>
        <translation>選擇</translation>
    </message>
    <message>
        <source>Steam</source>
        <translation>蒸氣</translation>
    </message>
    <message>
        <source>Subscribe selected</source>
        <translation>訂閱已選</translation>
    </message>
    <message>
        <source>Unsubscribe selected</source>
        <translation>取消訂閱所選內容</translation>
    </message>
    <message>
        <source>Delete</source>
        <translation>刪除</translation>
    </message>
</context>
<context>
    <name>CollectionImport</name>
    <message>
        <source>Add Workshop collection link</source>
        <translation>添加工作坊合集鏈接</translation>
    </message>
    <message>
        <source>Invalid Link</source>
        <translation>無效的鏈接</translation>
    </message>
    <message>
        <source>Invalid Workshop collection link. Please enter a valid Workshop collection link.</source>
        <translation>無效的工作坊合集鏈接。請輸入有效的合集鏈接。</translation>
    </message>
    <message>
        <source>Incomplete import</source>
        <translation>導入不完整</translation>
    </message>
    <message>
        <source>{count} mods could not be imported due to missing package ids. This may happen if you don&apos;t have all the mods downloaded.&lt;br&gt;&lt;br&gt;Try subscribing to the collection first</source>
        <translation>由於缺少套件 ID，無法匯入 {count} mod。如果您沒有下載所有模組，則可能會發生這種情況。 &lt;br&gt;&lt;br&gt;請先嘗試訂閱該合集</translation>
    </message>
</context>
<context>
    <name>DatabaseBuilder</name>
    <message>
        <source>No PublishedFileIDs</source>
        <translation>沒有已發佈的FileID</translation>
    </message>
    <message>
        <source>DB Builder query did not return any PublishedFileIDs!</source>
        <translation>DB Builder 查詢未傳回任何 PublishedFileID！</translation>
    </message>
    <message>
        <source>This is typically caused by invalid/missing Steam WebAPI key, or a connectivity issue to the Steam WebAPI.&lt;br&gt;PublishedFileIDs are needed to retrieve mods from Steam!</source>
        <translation>這通常是由於 Steam WebAPI 金鑰無效/遺失或 Steam WebAPI 連線問題造成的。 &lt;br&gt;需要 PublishedFileID 才能從 Steam 檢索模組！</translation>
    </message>
    <message>
        <source>Are you sure?</source>
        <translation>你確定嗎？</translation>
    </message>
    <message>
        <source>Here be dragons.</source>
        <translation>這裡有龍。</translation>
    </message>
    <message>
        <source>WARNING: It is NOT recommended to subscribe to this many mods at once via Steam. Steam has limitations in place seemingly intentionally and unintentionally for API subscriptions. It is highly recommended that you instead download these mods to a SteamCMD prefix by using SteamCMD. This can take longer due to rate limits, but you can also re-use the script generated by RimSort with a separate, authenticated instance of SteamCMD, if you do not want to anonymously download via RimSort.</source>
        <translation>警告：不建議透過 Steam 一次訂閱這麼多模組。 Steam 對 API 訂閱似乎有意無意地設定了限制。強烈建議您使用 SteamCMD 將這些 mod 下載到 SteamCMD 前綴。由於速率限制，這可能需要更長的時間，但如果您不想透過 RimSort 匿名下載，您也可以透過單獨的、經過驗證的 SteamCMD 實例重新使用 RimSort 產生的腳本。</translation>
    </message>
    <message>
        <source>Steam DB Builder</source>
        <translation>Steam 資料庫產生器</translation>
    </message>
    <message>
        <source>This operation will compare 2 databases, A &amp; B, by checking dependencies from A with dependencies from B.</source>
        <translation>此操作將透過檢查 A 的依賴關係與 B 的依賴關係來比較 2 個資料庫 A 和 B。</translation>
    </message>
    <message>
        <source>- This will produce an accurate comparison of dependency data between 2 Steam DBs.&lt;br&gt;A report of discrepancies is generated. You will be prompted for these paths in order:&lt;br&gt;&lt;br&gt;	1) Select input A&lt;br&gt;	2) Select input B</source>
        <translation>- 這將產生 2 個 Steam DB 之間的依賴性數據的準確比較。 &lt;br&gt;產生差異報告。系統會依序提示您輸入這些路徑：&lt;br&gt;&lt;br&gt; 1) 選擇輸入 A&lt;br&gt; 2) 選擇輸入 B</translation>
    </message>
    <message>
        <source>- This will effectively recursively overwrite A&apos;s key/value with B&apos;s key/value to the resultant database.&lt;br&gt;- Exceptions will not be recursively updated. Instead, they will be overwritten with B&apos;s key entirely.&lt;br&gt;- The following exceptions will be made:&lt;br&gt;&lt;br&gt;	{DB_BUILDER_RECURSE_EXCEPTIONS}&lt;br&gt;&lt;br&gt;The resultant database, C, is saved to a user-specified path. You will be prompted for these paths in order:&lt;br&gt;&lt;br&gt;	1) Select input A (db to-be-updated)&lt;br&gt;	2) Select input B (update source)&lt;br&gt;	3) Select output C (resultant db)</source>
        <translation>- 這將有效地遞歸地以 B 的鍵/值覆蓋結果資料庫中的 A 的鍵/值。 &lt;br&gt;- 異常不會被遞歸更新。相反，它們將被 B 的密鑰完全覆蓋。 &lt;br&gt;- 將出現以下例外：&lt;br&gt;&lt;br&gt; {DB_BUILDER_RECURSE_EXCEPTIONS}&lt;br&gt;&lt;br&gt;產生的資料庫 C 將儲存到使用者指定的路徑。系統會依序提示您輸入這些路徑：&lt;br&gt;&lt;br&gt; 1) 選擇輸入 A（要更新的資料庫）&lt;br&gt; 2) 選擇輸入 B（更新來源）&lt;br&gt; 3) 選擇輸出 C（產生的資料庫）</translation>
    </message>
    <message>
        <source>Steam DB comparison report: {count} found</source>
        <translation>Steam DB 比較報告：找到 {count} 個</translation>
    </message>
    <message>
        <source>Click &apos;Show Details&apos; to see the full report!</source>
        <translation>點擊“顯示詳細資訊”查看完整報告！</translation>
    </message>
    <message>
        <source>This operation will merge 2 databases, A &amp; B, by recursively updating A with B, barring exceptions.</source>
        <translation>此操作將透過遞歸地用 B 更新 A 來合併 2 個資料庫 A 和 B，除非有例外。</translation>
    </message>
    <message>
        <source>Save Error</source>
        <translation>儲存錯誤</translation>
    </message>
    <message>
        <source>Failed to save merged database</source>
        <translation>儲存合併資料庫失敗</translation>
    </message>
    <message>
        <source>Error: {e}</source>
        <translation>錯誤：{e}</translation>
    </message>
</context>
<context>
    <name>DownloadRimWorldDialog</name>
    <message>
        <source>Download RimWorld Version</source>
        <translation>下載環世界版本</translation>
    </message>
    <message>
        <source>Version:</source>
        <translation>版本：</translation>
    </message>
    <message>
        <source>Browse</source>
        <translation>瀏覽</translation>
    </message>
    <message>
        <source>Destination:</source>
        <translation>目的地：</translation>
    </message>
    <message>
        <source>Steam Username</source>
        <translation>蒸汽用戶名</translation>
    </message>
    <message>
        <source>Steam Username:</source>
        <translation>蒸汽用戶名：</translation>
    </message>
    <message>
        <source>Download</source>
        <translation>下載</translation>
    </message>
    <message>
        <source>Note: An interactive console will open. You will be prompted to enter your password and Steam Guard code if required.</source>
        <translation>注意：將開啟一個互動式控制台。如果需要，系統將提示您輸入密碼和 Steam 令牌代碼。</translation>
    </message>
    <message>
        <source>Select Destination Folder</source>
        <translation>選擇目標資料夾</translation>
    </message>
    <message>
        <source>Error</source>
        <translation>錯誤</translation>
    </message>
    <message>
        <source>Please select a version.</source>
        <translation>請選擇一個版本。</translation>
    </message>
    <message>
        <source>Please select a destination folder.</source>
        <translation>請選擇目標資料夾。</translation>
    </message>
    <message>
        <source>Please enter your Steam username.</source>
        <translation>請輸入您的 Steam 使用者名稱。</translation>
    </message>
    <message>
        <source>Could not determine depot IDs for this platform.</source>
        <translation>無法確定該平台的軟體倉庫 ID。</translation>
    </message>
    <message>
        <source>SteamCMD is not set up. Please set it up in the settings first.</source>
        <translation>SteamCMD 未設定。請先在設定中進行設定。</translation>
    </message>
    <message>
        <source>Download Started</source>
        <translation>下載開始</translation>
    </message>
    <message>
        <source>SteamCMD has been launched in a new terminal window.
Please follow the prompts to complete the download.</source>
        <translation>SteamCMD 已在新的終端機視窗中啟動。
請依照指示完成下載。</translation>
    </message>
    <message>
        <source>Failed to start download: {e}</source>
        <translation>無法開始下載：{e}</translation>
    </message>
</context>
<context>
    <name>DuplicateModsPanel</name>
    <message>
        <source>RimSort - Duplicate Mods Found</source>
        <translation>RimSort - 發現重複模組</translation>
    </message>
    <message>
        <source>Duplicate mods detected!</source>
        <translation>檢測到重複的模組！</translation>
    </message>
    <message>
        <source>
The following table displays duplicate mods grouped by package ID. Select which versions to keep and choose an action.</source>
        <translation>下表顯示了按包 ID 分組的重複 mod。選擇要保留的版本並選擇操作。</translation>
    </message>
    <message>
        <source>Delete Selected Mods</source>
        <translation>刪除選定的模組</translation>
    </message>
</context>
<context>
    <name>FatalErrorDialog</name>
    <message>
        <source>Show Details</source>
        <translation>顯示詳情</translation>
    </message>
    <message>
        <source>Close</source>
        <translation>關閉</translation>
    </message>
    <message>
        <source>Open Log Directory</source>
        <translation>開啟日誌目錄</translation>
    </message>
    <message>
        <source>Upload Log</source>
        <translation>上傳日誌</translation>
    </message>
    <message>
        <source>Upload log to RimSort Logs</source>
        <translation>將日誌上傳到 RimSort 日誌</translation>
    </message>
    <message>
        <source>Hide Details</source>
        <translation>隱藏詳情</translation>
    </message>
</context>
<context>
    <name>FileSearchController</name>
    <message>
        <source>Preparing search...</source>
        <translation>正在準備搜索...</translation>
    </message>
    <message>
        <source>Starting new search...</source>
        <translation>正在開始新搜索...</translation>
    </message>
    <message>
        <source>Active Mods Error</source>
        <translation>啟用模組錯誤</translation>
    </message>
    <message>
        <source>No active mods found</source>
        <translation>未找到啟用的模組</translation>
    </message>
    <message>
        <source>Inactive Mods Error</source>
        <translation>未啟用模組錯誤</translation>
    </message>
    <message>
        <source>No inactive mods found</source>
        <translation>未找到未啟用的模組</translation>
    </message>
    <message>
        <source>Stopping search...</source>
        <translation>正在停止搜索...</translation>
    </message>
    <message>
        <source>Search stopped by user</source>
        <translation>搜索已被用戶終止</translation>
    </message>
    <message>
        <source>Regular Expression Error</source>
        <translation>正則表達式錯誤</translation>
    </message>
    <message>
        <source>There was an error with your regular expression pattern.</source>
        <translation>你的正則表達式有誤。</translation>
    </message>
    <message>
        <source>{error_msg}&lt;br&gt;&lt;br&gt;Try simplifying your pattern or check for syntax errors.</source>
        <translation>{error_msg}&lt;br&gt;&lt;br&gt;嘗試簡化您的模式或檢查語法錯誤。</translation>
    </message>
    <message>
        <source>{error_msg}&lt;br&gt;&lt;br&gt;Try running RimSort with administrator privileges or check folder permissions.</source>
        <translation>{error_msg}&lt;br&gt;&lt;br&gt;嘗試使用管理員權限執行 RimSort 或檢查資料夾權限。</translation>
    </message>
    <message>
        <source>{error_msg}&lt;br&gt;&lt;br&gt;Try searching in smaller batches or use the &apos;streaming search&apos; method for very large files.</source>
        <translation>{error_msg}&lt;br&gt;&lt;br&gt;嘗試小批量搜尋或對非常大的檔案使用「串流搜尋」方法。</translation>
    </message>
    <message>
        <source>{error_msg}&lt;br&gt;&lt;br&gt;Please check your settings and try again.</source>
        <translation>{error_msg}&lt;br&gt;&lt;br&gt;請檢查您的設定並重試。</translation>
    </message>
    <message>
        <source>File Access Error</source>
        <translation>文件訪問錯誤</translation>
    </message>
    <message>
        <source>RimSort doesn&apos;t have permission to access some files.</source>
        <translation>RimSort 沒有權限訪問部分文件。</translation>
    </message>
    <message>
        <source>Memory Error</source>
        <translation>內存錯誤</translation>
    </message>
    <message>
        <source>RimSort ran out of memory while searching.</source>
        <translation>RimSort 在搜索時內存不足。</translation>
    </message>
    <message>
        <source>Search Error</source>
        <translation>搜索錯誤</translation>
    </message>
    <message>
        <source>An error occurred during the search.</source>
        <translation>搜索過程中發生錯誤。</translation>
    </message>
    <message>
        <source>Search failed: {error_msg}...</source>
        <translation>搜索失敗：{error_msg}...</translation>
    </message>
    <message>
        <source>Filter: {visible_rows} of {rowCount} results visible</source>
        <translation>篩選：{visible_rows} / {rowCount} 個結果可見</translation>
    </message>
    <message>
        <source>Location Not Set</source>
        <translation>路徑未設置</translation>
    </message>
    <message>
        <source>No valid search location is available for the selected scope. Please configure your game folders in the settings.</source>
        <translation>在此搜索範圍內沒有可用的搜索路徑。請在設置中配置遊戲資料夾。</translation>
    </message>
</context>
<context>
    <name>FileSearchDialog</name>
    <message>
        <source>Search for:</source>
        <translation>搜索內容：</translation>
    </message>
    <message>
        <source>Enter text to search for in files</source>
        <translation>輸入要在文件中搜索的文本</translation>
    </message>
    <message>
        <source>Recent Searches</source>
        <translation>最近搜索</translation>
    </message>
    <message>
        <source>Search in:</source>
        <translation>搜索範圍：</translation>
    </message>
    <message>
        <source>active mods</source>
        <translation>啟用的模組</translation>
    </message>
    <message>
        <source>inactive mods</source>
        <translation>未啟用的模組</translation>
    </message>
    <message>
        <source>all mods</source>
        <translation>所有的模組</translation>
    </message>
    <message>
        <source>configs folder</source>
        <translation>配置資料夾</translation>
    </message>
    <message>
        <source>Search Options:</source>
        <translation>搜索選項：</translation>
    </message>
    <message>
        <source>Case sensitive</source>
        <translation>區分大小寫</translation>
    </message>
    <message>
        <source>Match exact case when searching</source>
        <translation>搜索時區分大小寫</translation>
    </message>
    <message>
        <source>Use regex (pattern search)</source>
        <translation>使用正則表達式</translation>
    </message>
    <message>
        <source>Enable to use regular expressions in search
Examples:
- &apos;def.*\(&apos; to find function definitions
- &apos;&lt;[^&gt;]+&gt;&apos; to find XML tags
- &apos;\d+\.\d+(\.\d+)?&apos; to find version numbers</source>
        <translation>使用正則表達式（模式搜索）
示例：
- &apos;def.*\(&apos; 查找函數定義
- &apos;&lt;[^&gt;]+&gt;&apos; 查找 XML 標籤
- &apos;\d+\.\d+(\.\d+)?&apos; 查找版本號</translation>
    </message>
    <message>
        <source>XML files only</source>
        <translation>僅限 XML 文件</translation>
    </message>
    <message>
        <source>When checked, search only XML files and use optimized XML search.
When unchecked, search all file types with standard search.</source>
        <translation>選擇時，僅搜索 XML 文件，並使用優化的 XML 搜索方式。
取消選擇時，使用標準搜索方式搜索所有文件類型。</translation>
    </message>
    <message>
        <source>Exclude from Search:</source>
        <translation>在搜索中排除：</translation>
    </message>
    <message>
        <source>Skip translations</source>
        <translation>略過翻譯</translation>
    </message>
    <message>
        <source>Skip translation files to improve search speed</source>
        <translation>略過翻譯文件以提高搜索速度</translation>
    </message>
    <message>
        <source>Skip .git folder</source>
        <translation>略過 .git 資料夾</translation>
    </message>
    <message>
        <source>Skip Git repository folders</source>
        <translation>略過 Git 倉庫資料夾</translation>
    </message>
    <message>
        <source>Skip Source folder</source>
        <translation>略過 Source 資料夾</translation>
    </message>
    <message>
        <source>Skip Source folders containing C# code</source>
        <translation>略過包含 C# 代碼的 Source 資料夾</translation>
    </message>
    <message>
        <source>Skip Textures folder</source>
        <translation>略過 Textures 資料夾</translation>
    </message>
    <message>
        <source>Skip Textures folders containing images</source>
        <translation>略過包含圖像的 Textures 資料夾</translation>
    </message>
    <message>
        <source>Search method is automatically selected based on options</source>
        <translation>搜索方法將會根據選項自動處理</translation>
    </message>
    <message>
        <source>Search</source>
        <translation>搜索</translation>
    </message>
    <message>
        <source>Stop</source>
        <translation>暫停</translation>
    </message>
    <message>
        <source>Ready to search</source>
        <translation>準備搜索</translation>
    </message>
    <message>
        <source>Filter results:</source>
        <translation>篩選結果：</translation>
    </message>
    <message>
        <source>Filter results by mod name, file name, or path</source>
        <translation>通過模組名稱、檔案名稱、路徑，篩選結果</translation>
    </message>
    <message>
        <source>Search Results:</source>
        <translation>搜索結果：</translation>
    </message>
    <message>
        <source>Mod Name</source>
        <translation>模組名稱</translation>
    </message>
    <message>
        <source>File Name</source>
        <translation>檔案名稱</translation>
    </message>
    <message>
        <source>Path</source>
        <translation>路徑</translation>
    </message>
    <message>
        <source>Preview</source>
        <translation>預覽</translation>
    </message>
    <message>
        <source>Found {result_count} results</source>
        <translation>已找到 {result_count} 個結果</translation>
    </message>
    <message>
        <source>No results found</source>
        <translation>未找到結果</translation>
    </message>
    <message>
        <source>Open File (Enter)</source>
        <translation>開啟檔案（Enter）</translation>
    </message>
    <message>
        <source>Open Containing Folder (Ctrl+O)</source>
        <translation>開啟所在資料夾（Ctrl+O）</translation>
    </message>
    <message>
        <source>Copy Path (Ctrl+C)</source>
        <translation>複製路徑（Ctrl+C）</translation>
    </message>
    <message>
        <source>Open With...</source>
        <translation>用其他程序開啟</translation>
    </message>
    <message>
        <source>Notepad</source>
        <translation>記事本</translation>
    </message>
    <message>
        <source>VS Code</source>
        <translation>VS Code</translation>
    </message>
    <message>
        <source>Default Editor</source>
        <translation>預設編輯器</translation>
    </message>
    <message>
        <source>Clear Recent Searches</source>
        <translation>清除歷史記錄</translation>
    </message>
    <message>
        <source>Filter: {visible_rows} of {total_rows} results visible</source>
        <translation>篩選：{visible_rows} / {total_rows} 個結果可見</translation>
    </message>
    <message>
        <source>Found {total_rows} results</source>
        <translation>共找到 {total_rows} 個結果</translation>
    </message>
    <message>
        <source>Right-click a result for actions</source>
        <translation>右鍵單擊結果以進行操作</translation>
    </message>
    <message>
        <source>File Search</source>
        <translation>文件搜尋</translation>
    </message>
    <message>
        <source>Right-click for actions</source>
        <translation>右鍵單擊以進行操作</translation>
    </message>
</context>
<context>
    <name>FilterPanel</name>
    <message>
        <source>Mod Source</source>
        <translation>模組來源</translation>
    </message>
    <message>
        <source>Mod Type</source>
        <translation>模組類型</translation>
    </message>
    <message>
        <source>Tags</source>
        <translation>標籤</translation>
    </message>
    <message>
        <source>Select All</source>
        <translation>選擇全部</translation>
    </message>
    <message>
        <source>None</source>
        <translation>沒有任何</translation>
    </message>
    <message>
        <source>Clear All</source>
        <translation>全部清除</translation>
    </message>
</context>
<context>
    <name>GitHubModsPanel</name>
    <message>
        <source>RimSort - GitHub Mods</source>
        <translation>RimSort - GitHub Mods</translation>
    </message>
    <message>
        <source>GitHub Mods</source>
        <translation>GitHub 模組</translation>
    </message>
    <message>
        <source>
Manage mods installed from GitHub releases.</source>
        <translation>管理從 GitHub 版本安裝的 mod。</translation>
    </message>
    <message>
        <source>Check for Updates</source>
        <translation>檢查更新</translation>
    </message>
    <message>
        <source>Update Selected</source>
        <translation>更新所選內容</translation>
    </message>
    <message>
        <source>Uninstall</source>
        <translation>解除安裝</translation>
    </message>
    <message>
        <source>Delete mod completely</source>
        <translation>完全刪除模組</translation>
    </message>
    <message>
        <source>Convert to plain git mod</source>
        <translation>轉換為純 git mod</translation>
    </message>
    <message>
        <source>Delete mods</source>
        <translation>刪除模組</translation>
    </message>
    <message>
        <source>Delete the following mods completely? This cannot be undone.

{mod_list}</source>
        <translation>完全刪除以下模組嗎？此操作無法撤銷。

 {mod_list}</translation>
    </message>
    <message>
        <source>Deleted {n} mod(s).</source>
        <translation>已刪除 {n} 個模組。</translation>
    </message>
    <message>
        <source>File deletion failed for: {names}</source>
        <translation>檔案刪除失敗： {names}</translation>
    </message>
    <message>
        <source>Convert the following mods to git tracking? They will be updated via the Git Mod Updater instead of GitHub releases.

{mod_list}</source>
        <translation>將以下 mod 轉換為 git 追蹤？它們將透過 Git Mod Updater 而不是 GitHub 版本進行更新。

 {mod_list}</translation>
    </message>
    <message>
        <source>Release-based mods will be re-cloned from HEAD, replacing current files.</source>
        <translation>基於發布的 mod 將從 HEAD 重新克隆，取代目前檔案。</translation>
    </message>
    <message>
        <source>Convert to git tracking</source>
        <translation>轉換為 git 跟踪</translation>
    </message>
    <message>
        <source>Converted {n} mod(s) to git tracking.</source>
        <translation>將 {n} mod(s) 轉換為 git 追蹤。</translation>
    </message>
    <message>
        <source>Failed: {names}</source>
        <translation>失敗： {names}</translation>
    </message>
    <message>
        <source>Checking for updates...</source>
        <translation>正在檢查更新...</translation>
    </message>
    <message>
        <source>{count} update(s) available: {names}{suffix}</source>
        <translation>{count} 個可用更新：{names}{suffix}</translation>
    </message>
    <message>
        <source>All mods are up to date.</source>
        <translation>所有模組都是最新的。</translation>
    </message>
    <message>
        <source>Update check failed: {error}</source>
        <translation>更新檢查失敗： {error}</translation>
    </message>
</context>
<context>
    <name>IgnoreJsonEditor</name>
    <message>
        <source>RimSort - Manage Ignore List</source>
        <translation>RimSort - 管理忽略列表</translation>
    </message>
    <message>
        <source>Mods checked below will be removed from the ignore list.</source>
        <translation>下面選中的 Mod 將從忽略列表中刪除。</translation>
    </message>
    <message>
        <source>Remove Selected</source>
        <translation>刪除所選內容</translation>
    </message>
    <message>
        <source>Save</source>
        <translation>節省</translation>
    </message>
    <message>
        <source>Cancel</source>
        <translation>取消</translation>
    </message>
    <message>
        <source>Error</source>
        <translation>錯誤</translation>
    </message>
    <message>
        <source>Failed to load ignored mods: {e}</source>
        <translation>{e}</translation>
    </message>
    <message>
        <source>Success</source>
        <translation>成功</translation>
    </message>
    <message>
        <source>Ignore list has been saved successfully.</source>
        <translation>忽略列表已成功保存。</translation>
    </message>
    <message>
        <source>Failed to save changes to ignore list.</source>
        <translation>無法保存對忽略列表的更改。</translation>
    </message>
    <message>
        <source>Error saving changes: {e}</source>
        <translation>{e}</translation>
    </message>
</context>
<context>
    <name>InstanceController</name>
    <message>
        <source>Invalid archive path</source>
        <translation>存檔路徑無效</translation>
    </message>
    <message>
        <source>The provided archive path is invalid.</source>
        <translation>提供的存檔路徑無效。</translation>
    </message>
    <message>
        <source>Please provide a valid archive path.</source>
        <translation>請提供有效的存檔路徑。</translation>
    </message>
    <message>
        <source>Error restoring instance</source>
        <translation>恢復實例時出錯</translation>
    </message>
    <message>
        <source>An error occurred while reading instance archive: {e}</source>
        <translation>讀取實例存檔時發生錯誤：{e}</translation>
    </message>
</context>
<context>
    <name>InstanceService</name>
    <message>
        <source>Essential path(s)</source>
        <translation>基本路徑</translation>
    </message>
    <message>
        <source>Essential path(s) are invalid or not set!</source>
        <translation>基本路徑無效或未設定！</translation>
    </message>
    <message>
        <source>RimSort requires the below paths to be set.&lt;br/&gt;&lt;br/&gt;1) Game folder (Folder where RimWorld is installed).&lt;br/&gt;&lt;br/&gt;2) Config folder (Folder where ModsConfig.xml is located)&lt;br/&gt;&lt;br/&gt;3) Local mods folder (Mods folder inside the RimWorld installation).&lt;br/&gt;&lt;br/&gt;4) Steam mods folder (Only set if you use Steam user also enable Steam Client Integration)&lt;br/&gt;&lt;br/&gt;Try Using the autodetect functionality to set all paths automatically.&lt;br/&gt;&lt;br/&gt;Would you like to open the settings to configure them now?</source>
        <translation>RimSort 需要設定以下路徑。 &lt;br/&gt;&lt;br/&gt;1) 遊戲資料夾（安裝 RimWorld 的資料夾）。 &lt;br/&gt;&lt;br/&gt;2) Config 資料夾（ModsConfig.xml 所在的資料夾）&lt;br/&gt;&lt;br/&gt;3) 本地 mods 資料夾（RimWorld 安裝中的 Mods 資料夾）。 &lt;br/&gt;&lt;br/&gt;4) Steam mods 資料夾（僅在使用 Steam 用戶並啟用 Steam 用戶端時設定）整合）&lt;br/&gt;&lt;br/&gt;嘗試使用自動偵測功能自動設定所有路徑。 &lt;br/&gt;&lt;br/&gt;您想立即開啟設定來配置它們嗎？</translation>
    </message>
    <message>
        <source>Yes</source>
        <translation>是的</translation>
    </message>
    <message>
        <source>No</source>
        <translation>不</translation>
    </message>
    <message>
        <source>Provide instance name</source>
        <translation>提供實例名稱</translation>
    </message>
    <message>
        <source>Input a unique name for the backed up instance that is not &quot;{name}&quot;</source>
        <translation>輸入備份實例的唯一名稱，該名稱不是“{name}”</translation>
    </message>
    <message>
        <source>Compressing [{instance_name}] instance folder to archive...</source>
        <translation>正在壓縮 [{instance_name}] 實例資料夾以存檔...</translation>
    </message>
    <message>
        <source>Error compressing instance</source>
        <translation>壓縮實例時出錯</translation>
    </message>
    <message>
        <source>An error occurred while compressing instance folder: {e}</source>
        <translation>壓縮實例資料夾時發生錯誤：{e}</translation>
    </message>
    <message>
        <source>Please check the logs for more information.</source>
        <translation>請檢查日誌以取得更多資訊。</translation>
    </message>
    <message>
        <source>Error restoring instance</source>
        <translation>恢復實例時出錯</translation>
    </message>
    <message>
        <source>Archive not found at path: {input_path}</source>
        <translation>在路徑：{input_path} 處找不到存檔</translation>
    </message>
    <message>
        <source>An error occurred while reading instance archive: {e}</source>
        <translation>讀取實例存檔時發生錯誤：{e}</translation>
    </message>
    <message>
        <source>Instance folder exists</source>
        <translation>實例資料夾存在</translation>
    </message>
    <message>
        <source>Instance folder already exists: {instance_folder_path}</source>
        <translation>實例資料夾已存在：{instance_folder_path}</translation>
    </message>
    <message>
        <source>Do you want to continue and replace the existing instance folder?</source>
        <translation>您想繼續並替換現有實例資料夾嗎？</translation>
    </message>
    <message>
        <source>Replace</source>
        <translation>代替</translation>
    </message>
    <message>
        <source>Restoring instance [{name}] from archive...</source>
        <translation>正在從存檔中還原實例 [{name}]...</translation>
    </message>
    <message>
        <source>Invalid instance folder paths</source>
        <translation>實例資料夾路徑無效</translation>
    </message>
    <message>
        <source>Some folder paths from the restored instance are invalid and were cleared. Please reconfigure them in the settings</source>
        <translation>復原的實例中的某些資料夾路徑無效並已清除。請在設定中重新配置它們</translation>
    </message>
    <message>
        <source>Invalid paths: {path}</source>
        <translation>無效路徑：{path}</translation>
    </message>
    <message>
        <source>Couldn&apos;t restore steamcmd symlink/junction</source>
        <translation>無法恢復 steamcmd 符號鏈結/連接</translation>
    </message>
    <message>
        <source>The steamcmd symlink/junction could not be restored as the local folder is not set or invalid. The symlink/junction will need to be manually recreated.</source>
        <translation>由於本機資料夾未設定或無效，無法恢復 steamcmd 符號連結/連線。符號連結/連接需要手動重新建立。</translation>
    </message>
    <message>
        <source>An error occurred while restoring instance [{name}].</source>
        <translation>恢復實例 [{name}] 時發生錯誤。</translation>
    </message>
    <message>
        <source>The instance folder was not found after extracting the archive. Perhaps the archive is corrupt or the instance name is invalid.</source>
        <translation>解壓縮存檔後未找到實例資料夾。也許存檔已損壞或實例名稱無效。</translation>
    </message>
    <message>
        <source>Create new instance</source>
        <translation>建立新實例</translation>
    </message>
    <message>
        <source>Input a unique name of new instance that is not already used:</source>
        <translation>輸入尚未使用的新實例的唯一名稱：</translation>
    </message>
    <message>
        <source>Game content not found</source>
        <translation>找不到遊戲內容</translation>
    </message>
    <message>
        <source>Cannot clone this instance until its game content location is resolved.</source>
        <translation>在解析其遊戲內容位置之前，無法複製此實例。</translation>
    </message>
    <message>
        <source>Clone instance [{name}]</source>
        <translation>克隆實例 [{name}]</translation>
    </message>
    <message>
        <source>What would you like to do with the configured Workshop mods folder?</source>
        <translation>您想對配置好的 Workshop mods 資料夾做什麼？</translation>
    </message>
    <message>
        <source>Workshop folder: {folder}&lt;br&gt;&lt;br&gt;Option 1: Convert to SteamCMD&lt;br&gt;RimSort will copy all Workshop mods to the new instance&apos;s local mods folder, converting them to SteamCMD mods that you can manage inside the new instance. The Workshop folder will be ignored for this instance to prevent duplicate mods.&lt;br&gt;&lt;br&gt;Option 2: Keep Workshop Folder&lt;br&gt;The new instance will use the same Workshop folder as the original instance. You can change this later in the settings if needed.&lt;br&gt;&lt;br&gt;How would you like to proceed?</source>
        <translation>創意工坊資料夾：&lt;br&gt;&lt;br&gt;選項 1：轉換為 SteamCMD&lt;br&gt;RimSort 會將所有創意工坊模組複製到新實例的本機模組資料夾，將它們轉換為您可以在新實例中管理的 SteamCMD 模組。此實例的創意工坊資料夾將被忽略，以防止重複模組。 &lt;br&gt;&lt;br&gt;選項 2：保留創意工坊資料夾&lt;br&gt;新實例將使用與原始實例相同的創意工坊資料夾。如果需要，您可以稍後在設定中變更此設定。 &lt;br&gt;&lt;br&gt;您想如何繼續？ {folder}</translation>
    </message>
    <message>
        <source>Convert to SteamCMD</source>
        <translation>轉換為SteamCMD</translation>
    </message>
    <message>
        <source>Keep Workshop Folder</source>
        <translation>保留創意工坊資料夾</translation>
    </message>
    <message>
        <source>Cancelled</source>
        <translation>取消</translation>
    </message>
    <message>
        <source>Workshop mods not found</source>
        <translation>找不到創意工坊模組</translation>
    </message>
    <message>
        <source>Workshop mods folder at [{existing_instance_workshop_folder}] not found.</source>
        <translation>找不到 [{existing_instance_workshop_folder}] 處的創意工坊 mods 資料夾。</translation>
    </message>
    <message>
        <source>Error cloning instance</source>
        <translation>克隆實例時發生錯誤</translation>
    </message>
    <message>
        <source>Unable to clone instance.</source>
        <translation>無法克隆實例。</translation>
    </message>
    <message>
        <source>Please enter a valid, unique instance name. It cannot be &apos;{name}&apos; or empty.</source>
        <translation>請輸入有效、唯一的實例名稱。它不能是“{name}”或為空。</translation>
    </message>
    <message>
        <source>Create new instance [{instance_name}]</source>
        <translation>建立新實例 [{instance_name}]</translation>
    </message>
    <message>
        <source>Would you like to automatically generate run args for the new instance?</source>
        <translation>您想為新實例自動產生運行參數嗎？</translation>
    </message>
    <message>
        <source>This will try to generate run args for the new instance based on the configured Game/Config folders.&lt;br&gt;&lt;br&gt;Generated run arguments preview:&lt;br&gt;{preview}</source>
        <translation>這將嘗試根據配置的 Game/Config 資料夾為新實例產生運行參數。 &lt;br&gt;&lt;br&gt;產生的運行參數預覽：&lt;br&gt;{preview}</translation>
    </message>
    <message>
        <source>Error creating instance</source>
        <translation>建立實例時出錯</translation>
    </message>
    <message>
        <source>Unable to create new instance.</source>
        <translation>無法建立新實例。</translation>
    </message>
    <message>
        <source>Problem deleting instance</source>
        <translation>刪除實例時出現問題</translation>
    </message>
    <message>
        <source>Unable to delete instance {current_instance}.</source>
        <translation>無法刪除實例 {current_instance}。</translation>
    </message>
    <message>
        <source>The default instance cannot be deleted.</source>
        <translation>預設實例無法刪除。</translation>
    </message>
    <message>
        <source>Error deleting instance</source>
        <translation>刪除實例時發生錯誤</translation>
    </message>
    <message>
        <source>The selected instance does not exist.</source>
        <translation>所選實例不存在。</translation>
    </message>
    <message>
        <source>Delete instance {current_instance}</source>
        <translation>刪除實例 {current_instance}</translation>
    </message>
    <message>
        <source>Are you sure you want to delete the selected instance and all of its data?</source>
        <translation>您確定要刪除所選實例及其所有資料嗎？</translation>
    </message>
    <message>
        <source>This action cannot be undone.</source>
        <translation>此操作無法撤銷。</translation>
    </message>
</context>
<context>
    <name>LanguageController</name>
    <message>
        <source>Language Changed</source>
        <translation>語言已更改</translation>
    </message>
    <message>
        <source>The language has been updated.</source>
        <translation>語言已更新</translation>
    </message>
    <message>
        <source>Restart the application to apply the change. Restart now?</source>
        <translation>需要重啟應用程序以應用更改。現在重啟嗎？</translation>
    </message>
    <message>
        <source>Restart</source>
        <translation>重啟</translation>
    </message>
</context>
<context>
    <name>MainContent</name>
    <message>
        <source>Essential path(s)</source>
        <translation>必需路徑</translation>
    </message>
    <message>
        <source>Scanning mod sources and populating metadata...</source>
        <translation>正在掃描模組來源，加載數據中...</translation>
    </message>
    <message>
        <source>Metadata not loaded</source>
        <translation>元資料未載入</translation>
    </message>
    <message>
        <source>Mod metadata has not finished loading. Please wait and try again.</source>
        <translation>Mod 元資料尚未完成載入。請等待並重試。</translation>
    </message>
    <message>
        <source>Sorting algorithm not implemented</source>
        <translation>排序算法未實現</translation>
    </message>
    <message>
        <source>The selected sorting algorithm is not implemented</source>
        <translation>所選的排序算法未實現</translation>
    </message>
    <message>
        <source>Import failed</source>
        <translation>導入失敗</translation>
    </message>
    <message>
        <source>Could not read the selected mod list file.</source>
        <translation>無法讀取選定的模組清單檔案。</translation>
    </message>
    <message>
        <source>Failed to export to file</source>
        <translation>無法導出到文件</translation>
    </message>
    <message>
        <source>Failed to export active mods to file:</source>
        <translation>無法導出啟用模組列表到文件</translation>
    </message>
    <message>
        <source>Important</source>
        <translation>重要</translation>
    </message>
    <message>
        <source>Steam client integration not set up</source>
        <translation>Steam 客戶端集成尚未設置</translation>
    </message>
    <message>
        <source>Steam client integration is not set up. Please set it up to download mods using Steam</source>
        <translation>Steam 客戶端集成尚未設置。請設置以使用 Steam 下載模組</translation>
    </message>
    <message>
        <source>Download Rentry Mods</source>
        <translation>下載 Rentry 模組</translation>
    </message>
    <message>
        <source>Please select a download method.</source>
        <translation>請選擇一種下載方式。</translation>
    </message>
    <message>
        <source>Select which method you want to use to download missing Rentry mods.</source>
        <translation>請選擇你想要用來下載缺失 Rentry 模組的方法。</translation>
    </message>
    <message>
        <source>Export active mod list</source>
        <translation>導出啟用模組列表</translation>
    </message>
    <message>
        <source>Copied active mod list report to clipboard...</source>
        <translation>複製啟用模組列表報告到剪切板...</translation>
    </message>
    <message>
        <source>Click &quot;Show Details&quot; to see the full report!</source>
        <translation>點擊【顯示詳細資訊】以查看完整報告！</translation>
    </message>
    <message>
        <source>Report too long</source>
        <translation>報告太長</translation>
    </message>
    <message>
        <source>Even the first mod exceeds the 200,000 character limit.</source>
        <translation>即使第一個 mod 也超過了 200,000 字符的限制。</translation>
    </message>
    <message>
        <source>Cannot upload this report to Rentry.co.</source>
        <translation>無法將此報告上傳到 Rentry.co。</translation>
    </message>
    <message>
        <source>The mod list report exceeds 200,000 characters.</source>
        <translation>Mod 列表報告超過 200,000 個字符。</translation>
    </message>
    <message>
        <source>Rentry.co may reject uploads that are too long. Would you like to truncate the report to the first {max_mods} mods or cancel the upload?</source>
        <translation>Rentry.co 可能會拒絕太長的上傳。您想要將報告截斷到前 {max_mods} 個模組或取消上傳嗎？</translation>
    </message>
    <message>
        <source>Truncate to the first {max_mods} mods</source>
        <translation>截斷到第一個 {max_mods} 個 mod</translation>
    </message>
    <message>
        <source>Uploaded active mod list</source>
        <translation>上傳啟用的模組列表</translation>
    </message>
    <message>
        <source>Uploaded active mod list report to Rentry.co! The URL has been copied to your clipboard:&lt;br&gt;&lt;br&gt;{url}</source>
        <translation>已將活躍模組清單報告上傳至 Rentry.co！該網址已複製到您的剪貼簿：&lt;br&gt;&lt;br&gt;{url}</translation>
    </message>
    <message>
        <source>Failed to upload</source>
        <translation>上傳失敗</translation>
    </message>
    <message>
        <source>Failed to upload exported active mod list to Rentry.co</source>
        <translation>上傳導出的啟用模組列表到 Rentry.co 失敗</translation>
    </message>
    <message>
        <source>Could not open directory</source>
        <translation>無法開啟目錄</translation>
    </message>
    <message>
        <source>{directory_name} path does not exist or is not set.</source>
        <translation>{directory_name} 路徑不存在或未設置。</translation>
    </message>
    <message>
        <source>Would you like to set the path now?</source>
        <translation>是否要現在設置路徑？</translation>
    </message>
    <message>
        <source>Open settings</source>
        <translation>開啟設置</translation>
    </message>
    <message>
        <source>File not found</source>
        <translation>無法找到文件</translation>
    </message>
    <message>
        <source>The file you are trying to upload does not exist.</source>
        <translation>你嘗試上傳的文件不存在。</translation>
    </message>
    <message>
        <source>File: {path}</source>
        <translation>文件：{path}</translation>
    </message>
    <message>
        <source>Upload failed</source>
        <translation>Upload failed</translation>
    </message>
    <message>
        <source>Failed to upload log file to RimSort Logs.</source>
        <translation>Failed to upload log file to RimSort Logs.</translation>
    </message>
    <message>
        <source>Uploaded file</source>
        <translation>上傳文件</translation>
    </message>
    <message>
        <source>Failed to upload file.</source>
        <translation>上傳文件失敗</translation>
    </message>
    <message>
        <source>Game or config location is not set</source>
        <translation>未設定遊戲或配置位置</translation>
    </message>
    <message>
        <source>Configure game and config locations before saving a mod list.</source>
        <translation>在儲存模組清單之前配置遊戲和配置位置。</translation>
    </message>
    <message>
        <source>Configured game location: {path}</source>
        <translation>配置的遊戲位置：{path}</translation>
    </message>
    <message>
        <source>Checked content locations: {paths}</source>
        <translation>檢查的內容位置：{paths}</translation>
    </message>
    <message>
        <source>Discovered Data location: {path}</source>
        <translation>發現資料位置：{path}</translation>
    </message>
    <message>
        <source>Not found</source>
        <translation>未找到</translation>
    </message>
    <message>
        <source>Missing official modules: {package_ids}</source>
        <translation>缺少官方模組：{package_ids}</translation>
    </message>
    <message>
        <source>The existing ModsConfig.xml could not be read or validated.</source>
        <translation>無法讀取或驗證現有的 ModsConfig.xml。</translation>
    </message>
    <message>
        <source>Incomplete game content discovery</source>
        <translation>Incomplete game content discovery</translation>
    </message>
    <message>
        <source>RimSort could not verify all official game content. Saving this list may remove Core or enabled DLC from ModsConfig.xml. Check the game content paths before continuing.</source>
        <translation>RimSort could not verify all official game content. Saving this list may remove Core or enabled DLC from ModsConfig.xml. Check the game content paths before continuing.</translation>
    </message>
    <message>
        <source>Save anyway</source>
        <translation>無論如何都要保存</translation>
    </message>
    <message>
        <source>Could not save active mods</source>
        <translation>無法保存啟用模組</translation>
    </message>
    <message>
        <source>Failed to save active mods to file:</source>
        <translation>無法將啟用模組保存到文件：</translation>
    </message>
    <message>
        <source>Confirm texture deletion</source>
        <translation>確認紋理刪除</translation>
    </message>
    <message>
        <source>This will delete all optimized .dds textures from your active mods</source>
        <translation>這將從您的活動模組中刪除所有優化的 .dds 紋理</translation>
    </message>
    <message>
        <source>Are you sure you want to delete all .dds textures? You can re-optimize them later if needed.</source>
        <translation>您確定要刪除所有 .dds 紋理嗎？如果需要，您可以稍後重新優化它們。</translation>
    </message>
    <message>
        <source>Delete textures</source>
        <translation>刪除紋理</translation>
    </message>
    <message>
        <source>No valid paths for todds</source>
        <translation>todds 沒有有效路徑</translation>
    </message>
    <message>
        <source>todds could not find any valid mod folders to process.</source>
        <translation>todds 找不到任何有效的 mod 資料夾來處理。</translation>
    </message>
    <message>
        <source>Confirm ACF import</source>
        <translation>確認 ACF 導入</translation>
    </message>
    <message>
        <source>This will replace your current steamcmd .acf file</source>
        <translation>這將替換您當前的 steamcmd .acf 文件</translation>
    </message>
    <message>
        <source>Are you sure you want to import .acf? This only works for steamcmd</source>
        <translation>您確定要導入 .acf 嗎？這只適用於 steamcmd</translation>
    </message>
    <message>
        <source>Import .acf</source>
        <translation>導入.acf</translation>
    </message>
    <message>
        <source>Export Error</source>
        <translation>導出錯誤</translation>
    </message>
    <message>
        <source>ACF file not found at: {acf_path}</source>
        <translation>在以下位置找不到 ACF 文件：{acf_path}</translation>
    </message>
    <message>
        <source>Export Success</source>
        <translation>導出成功</translation>
    </message>
    <message>
        <source>Successfully exported ACF to {file_path}</source>
        <translation>已成功將 ACF 導出到 {file_path}</translation>
    </message>
    <message>
        <source>Export failed: Permission denied - check file permissions</source>
        <translation>導出失敗：權限被拒絕 - 檢查文件權限</translation>
    </message>
    <message>
        <source>Export failed: {e}</source>
        <translation>導出失敗：{e}</translation>
    </message>
    <message>
        <source>Checking Steam Workshop mods for updates...</source>
        <translation>正在檢查 Steam 工作坊模組的更新...</translation>
    </message>
    <message>
        <source>Failed to check for Workshop updates</source>
        <translation>Failed to check for Workshop updates</translation>
    </message>
    <message>
        <source>No Workshop mods to check for updates</source>
        <translation>沒有創意工坊模組來檢查更新</translation>
    </message>
    <message>
        <source>Unable to check for updates</source>
        <translation>無法檢查更新</translation>
    </message>
    <message>
        <source>All Workshop mods appear to be up to date!</source>
        <translation>所有工作坊模組似乎都是最新的！</translation>
    </message>
    <message>
        <source>Steam Client Integration is disabled</source>
        <translation>Steam 客戶端集成已禁用</translation>
    </message>
    <message>
        <source>RimSort - SteamCMD setup</source>
        <translation>RimSort - SteamCMD 安裝</translation>
    </message>
    <message>
        <source>Unable to create SteamCMD runner!</source>
        <translation>無法創建SteamCMD Runner！</translation>
    </message>
    <message>
        <source>There is an active process already running!</source>
        <translation>有一個活動進程正在運行！</translation>
    </message>
    <message>
        <source>Unable to initiate SteamCMD installation. Local mods path not set!</source>
        <translation>無法啟動SteamCMD安裝。本地模組路徑未設置！</translation>
    </message>
    <message>
        <source>Please configure local mods path in Settings before attempting to install.</source>
        <translation>請在嘗試安裝之前在設置中配置本地模組路徑。</translation>
    </message>
    <message>
        <source>RimSort</source>
        <translation>RimSort</translation>
    </message>
    <message>
        <source>No PublishedFileIds were supplied in operation.</source>
        <translation>操作中未提供任何 PublishedFileIds</translation>
    </message>
    <message>
        <source>Please add mods to list before attempting to download.</source>
        <translation>請在嘗試下載之前將模組添加到列表中。</translation>
    </message>
    <message>
        <source>RimSort - SteamCMD downloader</source>
        <translation>RimSort - SteamCMD 下載器</translation>
    </message>
    <message>
        <source>SteamCMD not found</source>
        <translation>找不到 SteamCMD</translation>
    </message>
    <message>
        <source>SteamCMD executable was not found.</source>
        <translation>找不到 SteamCMD 的可執行程序</translation>
    </message>
    <message>
        <source>Please setup an existing SteamCMD prefix, or setup a new prefix with &quot;Setup SteamCMD&quot;.</source>
        <translation>請設置一個現有的 SteamCMD 前綴，或使用 &quot;Setup SteamCMD&quot; 設置一個新的前綴。</translation>
    </message>
    <message>
        <source>Processing Steam subscription action(s) via Steamworks API...</source>
        <translation>通過 Steamworks API 處理 Steam 訂閱操作...</translation>
    </message>
    <message>
        <source>Download or select from local</source>
        <translation>下載或從本地選擇</translation>
    </message>
    <message>
        <source>Please select a ZIP file to add to the local mods directory.</source>
        <translation>請選擇一個 ZIP 文件以添加到本地模組目錄。</translation>
    </message>
    <message>
        <source>You can download a ZIP file from the internet, or select a file from your local machine.</source>
        <translation>你可以從互聯網下載一個 ZIP 文件，或者從你的本地選擇一個文件。</translation>
    </message>
    <message>
        <source>Enter zip file url</source>
        <translation>輸入 ZIP 文件 URL</translation>
    </message>
    <message>
        <source>Enter a zip file url (http/https) to download to local mods:</source>
        <translation>輸入一個 ZIP 文件 URL (http/https) 以下載到本地模組：</translation>
    </message>
    <message>
        <source>Failed to download zip file</source>
        <translation>下載 ZIP 文件失敗</translation>
    </message>
    <message>
        <source>The zip file could not be downloaded.</source>
        <translation>ZIP 文件無法下載</translation>
    </message>
    <message>
        <source>The selected file does not exist.</source>
        <translation>選中的文件不存在。</translation>
    </message>
    <message>
        <source>File: {file_path}</source>
        <translation>文件：{file_path}</translation>
    </message>
    <message>
        <source>Unsupported Compression Method</source>
        <translation>不支持的壓縮方法</translation>
    </message>
    <message>
        <source>This ZIP file uses a compression method that is not supported by this version.</source>
        <translation>此 ZIP 文件使用不支持的壓縮方法。</translation>
    </message>
    <message>
        <source>Failed to extract zip file</source>
        <translation>解壓 ZIP 文件失敗</translation>
    </message>
    <message>
        <source>The zip file could not be extracted.</source>
        <translation>ZIP 文件無法解壓。</translation>
    </message>
    <message>
        <source>Existing files or directories found</source>
        <translation>找到現有文件或目錄</translation>
    </message>
    <message>
        <source>All files in the archive already exist in the target path.</source>
        <translation>壓縮包中的所有文件已經存在於目標路徑中。</translation>
    </message>
    <message>
        <source>The following files or directories already exist in the target path:</source>
        <translation>以下文件或目錄已經存在於目標路徑中：</translation>
    </message>
    <message>
        <source>Extraction completed</source>
        <translation>解壓完成</translation>
    </message>
    <message>
        <source>The ZIP file was successfully extracted!</source>
        <translation>ZIP 文件成功解壓！</translation>
    </message>
    <message>
        <source>Extraction failed</source>
        <translation>解壓失敗</translation>
    </message>
    <message>
        <source>An error occurred during extraction.</source>
        <translation>在解壓過程中發生錯誤。</translation>
    </message>
    <message>
        <source>Git integration will not work without Git installed! Do you want to open download page for Git?&lt;br&gt;&lt;br&gt;If you just installed Git, please restart RimSort for the PATH changes to take effect.</source>
        <translation>如果沒有安裝 Git，Git 整合將無法運作！您想開啟 Git 下載頁面嗎？ &lt;br&gt;&lt;br&gt;如果您剛安裝了 Git，請重新啟動 RimSort 以使 PATH 變更生效。</translation>
    </message>
    <message>
        <source>This operation will overwrite the {rules_source} database located at the following path:&lt;br&gt;&lt;br&gt;{path}</source>
        <translation>此操作將覆寫位於下列路徑的 {rules_source} 資料庫：&lt;br&gt;&lt;br&gt;{path}</translation>
    </message>
    <message>
        <source>Invalid game folder</source>
        <translation>遊戲資料夾無效</translation>
    </message>
    <message>
        <source>RimWorld executable was not found in the configured game location.</source>
        <translation>在配置的遊戲位置中找不到 RimWorld 可執行檔。</translation>
    </message>
    <message>
        <source>Game content not found</source>
        <translation>找不到遊戲內容</translation>
    </message>
    <message>
        <source>The game executable is valid, but RimSort could not locate its content. The game may not find its Data or Mods folders. Check the game content paths before continuing.</source>
        <translation>游戏可执行文件有效，但 RimSort 无法找到其内容。游戏可能找不到其 Data 或 Mods 文件夹。在繼續之前檢查遊戲內容路徑。</translation>
    </message>
    <message>
        <source>Run anyway</source>
        <translation>無論如何都要跑</translation>
    </message>
    <message>
        <source>todds Optimization Failed</source>
        <translation>todds 優化失敗</translation>
    </message>
    <message>
        <source>todds texture optimization failed (exit code: {exit_code}), but the game will launch anyway.</source>
        <translation>todds 紋理優化失敗（退出代碼：{exit_code}），但遊戲仍會啟動。</translation>
    </message>
    <message>
        <source>Steam protocol launch requires Steam Client Integration to be enabled.</source>
        <translation>Steam 協議啟動需要啟用 Steam 客戶端集成。</translation>
    </message>
    <message>
        <source>Please enable Steam Client Integration in Settings → Steam to use this feature.</source>
        <translation>請在“設置”→“Steam”中啟用“Steam 客戶端集成”才能使用此功能。</translation>
    </message>
    <message>
        <source>Please configure &quot;Use This Instead&quot; database in settings.</source>
        <translation>請在設置中配置“使用此替代”數據庫。</translation>
    </message>
    <message>
        <source>No suggestions were found in the &quot;Use This Instead&quot; database.</source>
        <translation>在『改用此項』資料庫中沒有找到任何建議。</translation>
    </message>
    <message>
        <source>git not found</source>
        <translation>找不到 git</translation>
    </message>
    <message>
        <source>Essential path(s) are invalid or not set!</source>
        <translation>基本路徑無效或未設定！</translation>
    </message>
    <message>
        <source>RimSort requires the below paths to be set.&lt;br/&gt;&lt;br/&gt;1) Game folder (Folder where RimWorld is installed).&lt;br/&gt;&lt;br/&gt;2) Config folder (Folder where ModsConfig.xml is located)&lt;br/&gt;&lt;br/&gt;3) Local mods folder (Mods folder inside the RimWorld installation).&lt;br/&gt;&lt;br/&gt;4) Steam mods folder (Only set if you use Steam user also enable Steam Client Integration)&lt;br/&gt;&lt;br/&gt;Try Using the autodetect functionality to set all paths automatically.&lt;br/&gt;&lt;br/&gt;Would you like to open the settings to configure them now?</source>
        <translation>RimSort 需要設定以下路徑。 &lt;br/&gt;&lt;br/&gt;1) 遊戲資料夾（安裝 RimWorld 的資料夾）。 &lt;br/&gt;&lt;br/&gt;2) Config 資料夾（ModsConfig.xml 所在的資料夾）&lt;br/&gt;&lt;br/&gt;3) 本地 mods 資料夾（RimWorld 安裝中的 Mods 資料夾）。 &lt;br/&gt;&lt;br/&gt;4) Steam mods 資料夾（僅在使用 Steam 用戶並啟用 Steam 用戶端時設定）整合）&lt;br/&gt;&lt;br/&gt;嘗試使用自動偵測功能自動設定所有路徑。 &lt;br/&gt;&lt;br/&gt;您想立即開啟設定來配置它們嗎？</translation>
    </message>
    <message>
        <source>This may be caused by malformed settings or improper migration between versions or different mod manager.&lt;br&gt;&lt;br&gt;Try resetting your settings, selecting a different sorting algorithm, or deleting your settings file.&lt;br&gt;&lt;br&gt;If the issue persists, please report it to the developers.</source>
        <translation>這可能是由於格式錯誤的設定或版本或不同模組管理器之間的遷移不當造成的。 &lt;br&gt;&lt;br&gt;嘗試重置您的設定、選擇不同的排序演算法或刪除您的設定檔。 &lt;br&gt;&lt;br&gt;如果問題仍然存在，請將其報告給開發人員。</translation>
    </message>
    <message>
        <source>You will need to redo Rentry import again after downloads complete.&lt;br&gt;&lt;br&gt;If there missing mods after download completes, they will be shown inside the missing mods panel.&lt;br&gt;&lt;br&gt;If RimSort is still not able to download some mods, It&apos;s due to the mod data not being available in both Rentry link and steam database.</source>
        <translation>下載完成後，您需要重新進行 Rentry 匯入。 &lt;br&gt;&lt;br&gt;如果下載完成後缺少模組，它們將顯示在缺少模組面板中。 &lt;br&gt;&lt;br&gt;如果 RimSort 仍然無法下載某些模組，這是因為 Rentry 連結和 Steam 資料庫中都沒有模組資料。</translation>
    </message>
    <message>
        <source>Uploading {path_name} to RimSort Logs...</source>
        <translation>正在將 {path_name} 上傳到 RimSort 日誌...</translation>
    </message>
    <message>
        <source>Uploaded {path_name} to RimSort Logs</source>
        <translation>已將 {path_name} 上傳到 RimSort 日誌</translation>
    </message>
    <message>
        <source>The URL has been copied to your clipboard:&lt;br&gt;&lt;br&gt;{ret}</source>
        <translation>該網址已複製到您的剪貼簿：&lt;br&gt;&lt;br&gt;{ret}</translation>
    </message>
    <message>
        <source>Failed to upload to RimSort Logs</source>
        <translation>無法上傳至 RimSort 日誌</translation>
    </message>
    <message>
        <source>None of the configured mod folder paths exist on disk.&lt;br&gt;&lt;br&gt;Please verify your Local Mods and Workshop folders are correctly set in Settings, then try again.</source>
        <translation>磁碟上不存在已配置的 Mod 資料夾路徑。 &lt;br&gt;&lt;br&gt;請驗證您的本機 Mod 和創意工坊資料夾是否在「設定」中正確設置，然後再試一次。</translation>
    </message>
    <message>
        <source>RimSort was unable to check your Workshop mods for updates.</source>
        <translation>RimSort 無法檢查您的創意工坊模組是否有更新。</translation>
    </message>
    <message>
        <source>Update check partially completed</source>
        <translation>更新檢查部分完成</translation>
    </message>
    <message>
        <source>{failed} out of {total} Workshop mods could not be checked for updates.</source>
        <translation>無法檢查更新的 {failed} 個創意工坊模組（共 {total} 個）。</translation>
    </message>
    <message>
        <source>This feature requires Steam Client Integration to be enabled in Settings.&lt;br&gt;&lt;br&gt;Please enable Steam Client Integration if you own the game on Steam.</source>
        <translation>此功能需要在「設定」中啟用 Steam 用戶端整合。 &lt;br&gt;&lt;br&gt;如果您在 Steam 上擁有該遊戲，請啟用 Steam 用戶端整合。</translation>
    </message>
    <message>
        <source>File: {file_path}&lt;br&gt;Error: {e}</source>
        <translation>檔案：{file_path}&lt;br&gt;錯誤：{e}</translation>
    </message>
    <message>
        <source>How would you like to proceed?&lt;br&gt;&lt;br&gt;1) Overwrite All — Replace all existing files and directories.&lt;br&gt;2) Cancel — Abort the operation.</source>
        <translation>您想如何繼續？ &lt;br&gt;&lt;br&gt;1) 覆蓋全部 — 取代所有現有檔案和目錄。 &lt;br&gt;2) 取消 — 中止操作。</translation>
    </message>
    <message>
        <source>{conflicts_list}&lt;br&gt;&lt;br&gt;How would you like to proceed?&lt;br&gt;&lt;br&gt;1) Overwrite All — Replace all existing files and directories.&lt;br&gt;2) Skip Existing — Extract only new files and leave existing ones untouched.&lt;br&gt;3) Cancel — Abort the extraction.</source>
        <translation>{conflicts_list}&lt;br&gt;&lt;br&gt;您想如何繼續？ &lt;br&gt;&lt;br&gt;1) 覆蓋全部 — 取代所有現有檔案和目錄。 &lt;br&gt;2) 跳過現有 — 只提取新文件，不影響現有文件。 &lt;br&gt;3) 取消 — 中止擷取。</translation>
    </message>
    <message>
        <source>git executable was not found in $PATH!</source>
        <translation>在$ PATH中找不到 GIT 可執行文件！</translation>
    </message>
    <message>
        <source>Edit Steam DB repo</source>
        <translation>編輯 Steam 資料庫倉庫</translation>
    </message>
    <message>
        <source>Enter URL (https://github.com/AccountName/RepositoryName):</source>
        <translation>輸入 URL (https://github.com/AccountName/RepositoryName):</translation>
    </message>
    <message>
        <source>Edit Community Rules DB repo</source>
        <translation>編輯 社區規則 資料庫倉庫</translation>
    </message>
    <message>
        <source>Edit Steam WebAPI key</source>
        <translation>編輯 Steam WebAPI key</translation>
    </message>
    <message>
        <source>Enter your personal 32 character Steam WebAPI key here:</source>
        <translation>輸入你的個人 32 字符 Steam WebAPI key：</translation>
    </message>
    <message>
        <source>Failed to read existing database</source>
        <translation>讀取現有資料庫失敗</translation>
    </message>
    <message>
        <source>Failed to read the existing database!</source>
        <translation>無法讀取現有資料庫！</translation>
    </message>
    <message>
        <source>Path: {path}</source>
        <translation>路徑：{path}</translation>
    </message>
    <message>
        <source>RimSort - DB Builder</source>
        <translation>RimSort - 資料庫構建器</translation>
    </message>
    <message>
        <source>Do you want to continue?</source>
        <translation>你想要繼續嗎？</translation>
    </message>
    <message>
        <source>Edit SteamDB expiry:</source>
        <translation>編輯 SteamDB 有效期：</translation>
    </message>
    <message>
        <source>Enter your preferred expiry duration in seconds (default 1 week/604800 sec):</source>
        <translation>輸入你喜歡的有效期（預設 1 周/604800 秒）：</translation>
    </message>
    <message>
        <source>Tried configuring Dynamic Query with a value that is not an integer.</source>
        <translation>嘗試使用不是整數的值配置動態查詢。</translation>
    </message>
    <message>
        <source>Please reconfigure the expiry value with an integer in terms of the seconds from epoch you would like your query to expire.</source>
        <translation>請重新配置有效期值，以秒為單位，表示你希望查詢過期的時間。</translation>
    </message>
    <message>
        <source>You may experience longer loading times or higher memory usage.&lt;br&gt;&lt;br&gt;Check the todds output window for details.</source>
        <translation>您可能會遇到更長的載入時間或更高的記憶體使用量。 &lt;br&gt;&lt;br&gt;檢查 todds 輸出視窗以了解詳細資訊。</translation>
    </message>
    <message>
        <source>Use This Instead</source>
        <translation>改用此項</translation>
    </message>
    <message>
        <source>Unsaved Changes</source>
        <translation>未保存的更改</translation>
    </message>
    <message>
        <source>You have unsaved changes. What would you like to do?</source>
        <translation>你有未保存的更改。你想怎麼做？</translation>
    </message>
    <message>
        <source>Save and Run</source>
        <translation>保存並運行</translation>
    </message>
    <message>
        <source>Run Anyway</source>
        <translation>仍然運行</translation>
    </message>
    <message>
        <source>Import from RimWorld Save File</source>
        <translation>從 RimWorld 存檔文件導入</translation>
    </message>
    <message>
        <source>RimWorld save (*.rws);;All files (*.*)</source>
        <translation>RimWorld 存檔 (*.rws);;所有文件 (*.*)</translation>
    </message>
    <message>
        <source>Reset SteamCMD ACF data file</source>
        <translation>重置SteamCMD ACF數據文件</translation>
    </message>
    <message>
        <source>Are you sure you want to reset SteamCMD ACF data file?</source>
        <translation>您確定要重置SteamCMD ACF數據文件嗎？</translation>
    </message>
    <message>
        <source>This file is created and used by steamcmd to track mod informaton, This action cannot be undone.</source>
        <translation>該文件是由SteamCMD創建和使用的，用於跟蹤Mod Informaton，無法撤消此操作。</translation>
    </message>
    <message>
        <source>Successfully deleted SteamCMD ACF data file: {steamcmd_appworkshop_acf_path}</source>
        <translation>成功刪除Steamcmd ACF數據文件： {steamcmd_appworkshop_acf_path}</translation>
    </message>
    <message>
        <source>ACF data file will be recreated when you download mods using steamcmd next time.</source>
        <translation>下次使用SteamCMD下載MOD時，將重新創建ACF數據文件。</translation>
    </message>
    <message>
        <source>SteamCMD ACF data file does not exist</source>
        <translation>SteamCMD ACF數據文件不存在</translation>
    </message>
    <message>
        <source>ACf file does not exist. It will be created when you download mods using steamcmd.</source>
        <translation>ACF文件不存在。當您使用SteamCMD下載mod時，它將創建。</translation>
    </message>
    <message>
        <source>Failed to open file.</source>
        <translation>無法開啟文件。</translation>
    </message>
    <message>
        <source>Failed to open the file with default text editor. It may not exist.</source>
        <translation>無法使用預設文本編輯器開啟文件。它可能不存在。</translation>
    </message>
    <message>
        <source>Recent RimSort settings changes may be lost when you close the app. Try &lt;b&gt;Save&lt;/b&gt; again before quitting if you want to keep them.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>This save may be missing from Mod List History. Try &lt;b&gt;Save&lt;/b&gt; again if you want to record it.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Click &lt;b&gt;OK&lt;/b&gt; to continue launching RimWorld.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Mod list saved with warnings</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Your RimWorld mod list was saved.</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>MainContentController</name>
    <message>
        <source>GitHub Mod Updates Available</source>
        <translation>GitHub Mod 可用更新</translation>
    </message>
    <message>
        <source>{count} GitHub mod(s) have updates available.</source>
        <translation>{count} 個 GitHub mod 有可用更新。</translation>
    </message>
    <message>
        <source>Use Download → GitHub Mods to view and install updates.</source>
        <translation>使用下載 → GitHub Mods 查看和安裝更新。</translation>
    </message>
    <message>
        <source>Updated: {mods}</source>
        <translation>更新：{mods}</translation>
    </message>
    <message>
        <source>Failed: {mods}</source>
        <translation>失敗：{mods}</translation>
    </message>
    <message>
        <source>GitHub Auto-Update Complete</source>
        <translation>GitHub 自動更新完成</translation>
    </message>
    <message>
        <source>No Git Mods Found</source>
        <translation>No Git Mods Found</translation>
    </message>
    <message>
        <source>No git-based mods were found in your local mods folder.</source>
        <translation>在您的本機 mods 資料夾中找不到基於 git 的 mods。</translation>
    </message>
    <message>
        <source>No Repositories</source>
        <translation>沒有倉庫</translation>
    </message>
    <message>
        <source>No repositories provided for update check.</source>
        <translation>未提供用於更新檢查的倉庫。</translation>
    </message>
    <message>
        <source>Please select at least one repository to check.</source>
        <translation>請至少選擇一個倉庫進行檢查。</translation>
    </message>
    <message>
        <source>Invalid git repository</source>
        <translation>無效的 git 倉庫</translation>
    </message>
    <message>
        <source>Could not find a valid git repository.</source>
        <translation>無法找到有效的 git 倉庫。</translation>
    </message>
    <message>
        <source>Errors during update check</source>
        <translation>更新檢查期間發生錯誤</translation>
    </message>
    <message>
        <source>Some repositories encountered errors.</source>
        <translation>一些倉庫遇到了錯誤。</translation>
    </message>
    <message>
        <source>No updates found</source>
        <translation>未找到更新</translation>
    </message>
    <message>
        <source>All repositories are up to date.</source>
        <translation>所有倉庫都是最新的。</translation>
    </message>
    <message>
        <source>No new commits were found on remote branches.</source>
        <translation>在遠程分支上未找到新提交。</translation>
    </message>
    <message>
        <source>Git Updates Found</source>
        <translation>發現 Git 更新</translation>
    </message>
    <message>
        <source>{len} repositories have updates available.</source>
        <translation>{len} 個倉庫有可用更新。</translation>
    </message>
    <message>
        <source>Would you like to update them now?</source>
        <translation>你想現在更新它們嗎？</translation>
    </message>
    <message>
        <source>Update All</source>
        <translation>全部更新</translation>
    </message>
    <message>
        <source>Cancel</source>
        <translation>取消</translation>
    </message>
    <message>
        <source>Updates Completed</source>
        <translation>更新完成</translation>
    </message>
    <message>
        <source>All repositories updated successfully!</source>
        <translation>所有倉庫更新成功！</translation>
    </message>
    <message>
        <source>Failed to update repo!</source>
        <translation>無法更新倉庫！</translation>
    </message>
    <message>
        <source>All pull operations failed.</source>
        <translation>所有拉取操作均失敗。</translation>
    </message>
    <message>
        <source>{count} repositories could not be updated.</source>
        <translation>{count} 個倉庫無法更新。</translation>
    </message>
    <message>
        <source>Partial Updates Completed</source>
        <translation>部分更新完成</translation>
    </message>
    <message>
        <source>Some repositories updated successfully.</source>
        <translation>一些倉庫更新成功。</translation>
    </message>
    <message>
        <source>{success} succeeded, {failed} failed out of {total}.</source>
        <translation>{success} 個成功，{failed} 個失敗，共 {total} 個。</translation>
    </message>
    <message>
        <source>No repositories provided for push operation.</source>
        <translation>未提供用於推送操作的倉庫。</translation>
    </message>
    <message>
        <source>Please select at least one repository to push.</source>
        <translation>請至少選擇一個倉庫進行推送。</translation>
    </message>
    <message>
        <source>Push Options</source>
        <translation>推送選項</translation>
    </message>
    <message>
        <source>Push changes to remote repositories?</source>
        <translation>將更改推送到遠程倉庫嗎？</translation>
    </message>
    <message>
        <source>This will push local commits to the remote repositories.</source>
        <translation>這將把本地提交推送到遠程倉庫。</translation>
    </message>
    <message>
        <source>Push</source>
        <translation>推送</translation>
    </message>
    <message>
        <source>Force Push</source>
        <translation>強制推送</translation>
    </message>
    <message>
        <source>Use force push?</source>
        <translation>使用強制推送嗎？</translation>
    </message>
    <message>
        <source>Force push will overwrite remote history. Use with caution!</source>
        <translation>強制推送將覆蓋遠程歷史記錄。請謹慎使用！</translation>
    </message>
    <message>
        <source>Normal Push</source>
        <translation>正常推送</translation>
    </message>
    <message>
        <source>Push Completed</source>
        <translation>推送完成</translation>
    </message>
    <message>
        <source>All repositories pushed successfully!</source>
        <translation>所有倉庫推送成功！</translation>
    </message>
    <message>
        <source>{count} repositories were pushed.</source>
        <translation>{count} 個倉庫已推送。</translation>
    </message>
    <message>
        <source>Push Failed</source>
        <translation>推送失敗</translation>
    </message>
    <message>
        <source>All push operations failed.</source>
        <translation>所有推送操作均失敗。</translation>
    </message>
    <message>
        <source>{count} repositories could not be pushed.</source>
        <translation>{count} 個倉庫無法推送。</translation>
    </message>
    <message>
        <source>Successful pushes:
</source>
        <translation>成功推送：</translation>
    </message>
    <message>
        <source>Partial Push Completed</source>
        <translation>部分推送完成</translation>
    </message>
    <message>
        <source>Some repositories pushed successfully.</source>
        <translation>一些倉庫推送成功。</translation>
    </message>
    <message>
        <source>Clone Repository</source>
        <translation>克隆倉庫</translation>
    </message>
    <message>
        <source>Do you want to clone this repository?</source>
        <translation>你想克隆這個倉庫嗎？</translation>
    </message>
    <message>
        <source>Clone</source>
        <translation>克隆</translation>
    </message>
    <message>
        <source>Existing repository found</source>
        <translation>已找到現有倉庫</translation>
    </message>
    <message>
        <source>An existing local repo that matches this repository was found:</source>
        <translation>已找到與此倉庫匹配的現有本地倉庫：</translation>
    </message>
    <message>
        <source>{repo_folder}&lt;br/&gt;How would you like to handle? Choose option:&lt;br/&gt;&lt;br/&gt;1) Clone new repository (deletes existing and replaces)&lt;br/&gt;2) Update existing repository (in-place force-update)</source>
        <translation>倉庫：{repo_folder}&lt;br/&gt;你想如何處理？選擇一個選項：&lt;br/&gt;&lt;br/&gt;1) 克隆新倉庫（刪除現有倉庫並替換）&lt;br/&gt;2) 更新現有倉庫（就地強制更新）</translation>
    </message>
    <message>
        <source>Clone new</source>
        <translation>克隆新倉庫</translation>
    </message>
    <message>
        <source>Update existing</source>
        <translation>更新現有倉庫</translation>
    </message>
    <message>
        <source>Download failed</source>
        <translation>下載失敗</translation>
    </message>
    <message>
        <source>Failed to download database(s): {names}</source>
        <translation>無法下載資料庫：{names}</translation>
    </message>
    <message>
        <source>Please check your internet connection and the configured URL.</source>
        <translation>請檢查您的網路連線和配置的 URL。</translation>
    </message>
    <message>
        <source>Download complete</source>
        <translation>下載完成</translation>
    </message>
    <message>
        <source>Database(s) downloaded successfully: {names}</source>
        <translation>資料庫下載成功：{names}</translation>
    </message>
    <message>
        <source>Already up to date</source>
        <translation>已經是最新的了</translation>
    </message>
    <message>
        <source>Database(s) are already up to date: {names}</source>
        <translation>資料庫已是最新的：{names}</translation>
    </message>
    <message>
        <source>Repo retrieved</source>
        <translation>倉庫已檢索</translation>
    </message>
    <message>
        <source>The configured repository was cloned!</source>
        <translation>配置的倉庫已克隆！</translation>
    </message>
    <message>
        <source>Cloned to: {path}</source>
        <translation>克隆到：{path}</translation>
    </message>
    <message>
        <source>Failed to clone repo!</source>
        <translation>克隆倉庫失敗！</translation>
    </message>
    <message>
        <source>Enter git repo</source>
        <translation>輸入 git 倉庫</translation>
    </message>
    <message>
        <source>Enter a git repository url (http/https) to clone to local mods:</source>
        <translation>輸入一個 git 倉庫 url (http/https) 以克隆到本地模組：</translation>
    </message>
    <message>
        <source>GitHub Rate Limit</source>
        <translation>GitHub 速率限制</translation>
    </message>
    <message>
        <source>This repository is hosted on GitHub. You can install it as a GitHub Mod to track releases and manage versions, or clone it directly as a standard git mod.</source>
        <translation>該存儲庫託管在 GitHub 上。您可以將其安裝為 GitHub Mod 來追蹤發布和管理版本，或直接將其複製為標準 git mod。</translation>
    </message>
    <message>
        <source>No releases found for this repository. You can install it as a GitHub Mod tracking the latest commit (you&apos;ll be notified if releases are published in the future), or clone it directly as a standard git mod.</source>
        <translation>未找到此儲存庫的版本。您可以將其安裝為追蹤最新提交的 GitHub Mod（如果將來發布版本，您將收到通知），或直接將其複製為標準 git mod。</translation>
    </message>
    <message>
        <source>GitHub Repository Detected</source>
        <translation>偵測到 GitHub 儲存庫</translation>
    </message>
    <message>
        <source>Repository: {owner_repo}</source>
        <translation>儲存庫：{owner_repo}</translation>
    </message>
    <message>
        <source>Install as GitHub Mod</source>
        <translation>安裝為 GitHub Mod</translation>
    </message>
    <message>
        <source>Clone as Git Mod</source>
        <translation>克隆為 Git Mod</translation>
    </message>
    <message>
        <source>Select Version</source>
        <translation>選擇版本</translation>
    </message>
    <message>
        <source>Choose a version to install:</source>
        <translation>選擇要安裝的版本：</translation>
    </message>
    <message>
        <source>Select Asset</source>
        <translation>選擇資產</translation>
    </message>
    <message>
        <source>Multiple release assets found. Choose one:</source>
        <translation>發現多個發布資產。選擇一項：</translation>
    </message>
    <message>
        <source>No Release ZIP Found</source>
        <translation>未找到發布 ZIP</translation>
    </message>
    <message>
        <source>Release {tag} has no ZIP assets. Install from HEAD (latest commit) instead?</source>
        <translation>版本 {tag} 沒有 ZIP 資產。而是從 HEAD（最新提交）安裝？</translation>
    </message>
    <message>
        <source>The release only contains source archives, which may not work as a RimWorld mod.</source>
        <translation>此版本僅包含來源檔案，可能無法作為 RimWorld mod 使用。</translation>
    </message>
    <message>
        <source>Existing mod found</source>
        <translation>已找到現有模組</translation>
    </message>
    <message>
        <source>A mod folder already exists at this location: {path}</source>
        <translation>此位置已存在 mod 資料夾：{path}</translation>
    </message>
    <message>
        <source>Replace it with the GitHub mod?</source>
        <translation>用 GitHub mod 取代它嗎？</translation>
    </message>
    <message>
        <source>GitHub Install Failed</source>
        <translation>GitHub 安裝失敗</translation>
    </message>
    <message>
        <source>Failed to install GitHub mod: {error}</source>
        <translation>無法安裝 GitHub mod： {error}</translation>
    </message>
    <message>
        <source>GitHub Mod Installed</source>
        <translation>GitHub 模組已安裝</translation>
    </message>
    <message>
        <source>Successfully installed {owner_repo} ({version})</source>
        <translation>已成功安裝 {owner_repo}（） {version}</translation>
    </message>
    <message>
        <source>Release {tag} has no ZIP assets. Switch to HEAD instead?</source>
        <translation>版本 {tag} 沒有 ZIP 資產。改用 HEAD 嗎？</translation>
    </message>
    <message>
        <source>Version Switch Failed</source>
        <translation>版本切換失敗</translation>
    </message>
    <message>
        <source>Failed to switch version: {error}</source>
        <translation>切換版本失敗：{error}</translation>
    </message>
    <message>
        <source>Version Switched</source>
        <translation>版本切換</translation>
    </message>
    <message>
        <source>Switched {owner_repo} to {version}</source>
        <translation>已將 {owner_repo} 切換到 {version}</translation>
    </message>
    <message>
        <source>Invalid repository</source>
        <translation>無效的倉庫</translation>
    </message>
    <message>
        <source>Repository URL is empty or invalid.</source>
        <translation>倉庫 URL 為空或無效。</translation>
    </message>
    <message>
        <source>Please configure a valid repository URL in settings.</source>
        <translation>請在設置中配置一個有效的倉庫 URL。</translation>
    </message>
    <message>
        <source>An invalid repository was detected!</source>
        <translation>檢測到無效的倉庫</translation>
    </message>
    <message>
        <source>Invalid repository URL</source>
        <translation>無效的倉庫 URL</translation>
    </message>
    <message>
        <source>Failed to parse repository information from URL.</source>
        <translation>無法從 URL 解析倉庫資訊。</translation>
    </message>
    <message>
        <source>GitHub credentials missing</source>
        <translation>缺少 GitHub 憑據</translation>
    </message>
    <message>
        <source>GitHub username and token are required for database upload.</source>
        <translation>上傳資料庫需要 GitHub 用戶名和令牌。</translation>
    </message>
    <message>
        <source>Please configure your GitHub credentials in settings.</source>
        <translation>請在設置中配置你的 GitHub 憑據。</translation>
    </message>
    <message>
        <source>Repository not found</source>
        <translation>未找到倉庫</translation>
    </message>
    <message>
        <source>Local repository does not exist.</source>
        <translation>本地倉庫不存在。</translation>
    </message>
    <message>
        <source>Would you like to clone the repository first?</source>
        <translation>你想先克隆這個倉庫嗎？</translation>
    </message>
    <message>
        <source>File does not exist</source>
        <translation>文件不存在</translation>
    </message>
    <message>
        <source>Please ensure the file exists and then try to upload again!</source>
        <translation>請確保文件存在，然後嘗試再次上傳！</translation>
    </message>
    <message>
        <source>Invalid database</source>
        <translation>無效的資料庫</translation>
    </message>
    <message>
        <source>Database file does not contain version or timestamp.</source>
        <translation>資料庫文件不包含版本或時間戳。</translation>
    </message>
    <message>
        <source>File: {file_path}</source>
        <translation>文件：{file_path}</translation>
    </message>
    <message>
        <source>Database parse error</source>
        <translation>資料庫解析錯誤</translation>
    </message>
    <message>
        <source>Failed to read or parse database file.</source>
        <translation>無法讀取或解析資料庫文件。</translation>
    </message>
    <message>
        <source>GitHub API error</source>
        <translation>GitHub API 錯誤</translation>
    </message>
    <message>
        <source>Failed to connect to GitHub API.</source>
        <translation>無法連接到 GitHub API。</translation>
    </message>
    <message>
        <source>Fork created</source>
        <translation>已創建分支</translation>
    </message>
    <message>
        <source>Created fork of repository.</source>
        <translation>已創建倉庫的分支。</translation>
    </message>
    <message>
        <source>Fork creation failed</source>
        <translation>分支創建失敗</translation>
    </message>
    <message>
        <source>Failed to create fork of repository.</source>
        <translation>無法創建倉庫的分支。</translation>
    </message>
    <message>
        <source>Fork error</source>
        <translation>分支錯誤</translation>
    </message>
    <message>
        <source>Could not access or create fork repository.</source>
        <translation>無法訪問或創建分支倉庫。</translation>
    </message>
    <message>
        <source>Git repository error</source>
        <translation>Git 倉庫錯誤</translation>
    </message>
    <message>
        <source>Invalid git repository.</source>
        <translation>無效的 git 倉庫。</translation>
    </message>
    <message>
        <source>Stash failed</source>
        <translation>暫存失敗</translation>
    </message>
    <message>
        <source>Failed to stash uncommitted changes before pull.</source>
        <translation>在拉取之前暫存未提交的更改失敗。</translation>
    </message>
    <message>
        <source>Pull conflict</source>
        <translation>拉取衝突</translation>
    </message>
    <message>
        <source>Merge conflicts encountered during pull operation.</source>
        <translation>在拉取操作中遇到合併衝突。</translation>
    </message>
    <message>
        <source>Please manually resolve conflicts and try again.</source>
        <translation>請手動解決衝突，然後重試。</translation>
    </message>
    <message>
        <source>Pull failed</source>
        <translation>拉取失敗</translation>
    </message>
    <message>
        <source>Failed to pull latest changes from remote.</source>
        <translation>無法從遠程拉取最新更改。</translation>
    </message>
    <message>
        <source>Conflicts Auto-Resolved</source>
        <translation>衝突已自動解決</translation>
    </message>
    <message>
        <source>Merge conflicts were detected and automatically resolved.</source>
        <translation>檢測到合併衝突並已自動解決。</translation>
    </message>
    <message>
        <source>Your local changes conflicted with remote changes. The repository has been reset to a clean state with the latest remote changes. Your original changes are preserved in the database file and will be committed.</source>
        <translation>你的本地更改與遠程更改發生衝突。倉庫已重置為乾淨狀態，並應用了最新的遠程更改。你的原始更改已保存在資料庫文件中，並將被提交。</translation>
    </message>
    <message>
        <source>Stash restore warning</source>
        <translation>暫存恢復警告</translation>
    </message>
    <message>
        <source>Failed to restore stashed changes, but no conflicts detected.</source>
        <translation>無法恢復暫存的更改，但未檢測到衝突。</translation>
    </message>
    <message>
        <source>Continuing with current state. Your database changes should still be present.</source>
        <translation>繼續目前狀態。你的資料庫更改應該仍然存在。</translation>
    </message>
    <message>
        <source>Branch creation failed</source>
        <translation>分支創建失敗</translation>
    </message>
    <message>
        <source>Failed to create new branch for upload.</source>
        <translation>無法為上傳創建新分支。</translation>
    </message>
    <message>
        <source>Force push failed</source>
        <translation>強制推送失敗</translation>
    </message>
    <message>
        <source>Failed to force push changes to fork.</source>
        <translation>無法強制推送更改到分支。</translation>
    </message>
    <message>
        <source>Force push error</source>
        <translation>強制推送錯誤</translation>
    </message>
    <message>
        <source>Error occurred while force pushing to remote.</source>
        <translation>強制推送到遠程時發生錯誤。</translation>
    </message>
    <message>
        <source>Push failed</source>
        <translation>推送失敗</translation>
    </message>
    <message>
        <source>Failed to push changes to fork.</source>
        <translation>無法推送更改到分支。</translation>
    </message>
    <message>
        <source>No changes</source>
        <translation>沒有更改</translation>
    </message>
    <message>
        <source>No changes detected in database file.</source>
        <translation>在資料庫文件中未檢測到更改。</translation>
    </message>
    <message>
        <source>The database appears to be up to date with the remote repository.</source>
        <translation>資料庫似乎與遠程倉庫保持最新狀態。</translation>
    </message>
    <message>
        <source>Commit failed</source>
        <translation>提交失敗</translation>
    </message>
    <message>
        <source>Failed to stage and commit changes.</source>
        <translation>無法暫存和提交更改。</translation>
    </message>
    <message>
        <source>Git operation error</source>
        <translation>Git 操作錯誤</translation>
    </message>
    <message>
        <source>Failed to perform git operations.</source>
        <translation>無法執行 Git 操作。</translation>
    </message>
    <message>
        <source>Pull request created</source>
        <translation>創建了拉取請求</translation>
    </message>
    <message>
        <source>Successfully created pull request!</source>
        <translation>成功創建了拉取請求！</translation>
    </message>
    <message>
        <source>Pull request failed</source>
        <translation>拉取請求創建失敗</translation>
    </message>
    <message>
        <source>Failed to create pull request.</source>
        <translation>無法創建拉取請求。</translation>
    </message>
    <message>
        <source>Upload Steam Workshop Database</source>
        <translation>上傳 Steam Workshop 資料庫</translation>
    </message>
    <message>
        <source>Are you sure you want to upload the Steam Workshop database to GitHub?</source>
        <translation>你確定要將 Steam Workshop 資料庫上傳到 GitHub 嗎？</translation>
    </message>
    <message>
        <source>This will create a pull request with your local database changes.</source>
        <translation>這將創建一個包含你本地資料庫更改的拉取請求。</translation>
    </message>
    <message>
        <source>Upload</source>
        <translation>上傳</translation>
    </message>
    <message>
        <source>Upload Community Rules Database</source>
        <translation>上傳社區規則資料庫</translation>
    </message>
    <message>
        <source>{count} mod(s) were auto-updated.&lt;br&gt;&lt;br&gt;{summary}&lt;br&gt;&lt;br&gt;The updated versions won&apos;t appear until you refresh. Refresh now?</source>
        <translation>{count} 個 mod(s) 已自動更新。 &lt;br&gt;&lt;br&gt;{summary}&lt;br&gt;&lt;br&gt;刷新後才會顯示更新的版本。現在刷新？</translation>
    </message>
    <message>
        <source>Successful updates:&lt;br&gt;</source>
        <translation>成功更新：&lt;br&gt;</translation>
    </message>
    <message>
        <source>Repository: {repo_url}&lt;br&gt;Destination: {dest}</source>
        <translation>儲存庫：{repo_url}&lt;br&gt;目的地：{dest}</translation>
    </message>
    <message>
        <source>The configured repo failed to clone/initialize!&lt;br&gt;&lt;br&gt;Are you connected to the Internet?&lt;br&gt;&lt;br&gt;Is your configured repo valid?</source>
        <translation>配置的儲存庫無法克隆/初始化！ &lt;br&gt;&lt;br&gt;您是否已連線到 Internet？ &lt;br&gt;&lt;br&gt;您配置的儲存庫是否有效？</translation>
    </message>
    <message>
        <source>Please reconfigure a repository in settings!&lt;br&gt;A valid repository is a repository URL which is not empty and is prefixed with &quot;http://&quot; or &quot;https://&quot;</source>
        <translation>請在設定中重新配置儲存庫！ &lt;br&gt;有效的儲存庫是不為空且前綴為「http://」或「https://」的儲存庫 URL</translation>
    </message>
    <message>
        <source>URL: {repo_url}&lt;br&gt;Error: {error}</source>
        <translation>網址：{repo_url}&lt;br&gt;錯誤：{error}</translation>
    </message>
    <message>
        <source>File not found:&lt;br&gt;{file_full_path}&lt;br&gt;Repository:&lt;br&gt;{repo_url}</source>
        <translation>未找到檔案：&lt;br&gt;{file_full_path}&lt;br&gt;儲存庫：&lt;br&gt;{repo_url}</translation>
    </message>
    <message>
        <source>Fork: {fork_name}&lt;br&gt;Please wait a moment for GitHub to set up the fork.</source>
        <translation>分叉：{fork_name}&lt;br&gt;請稍等 GitHub 來設定分叉。</translation>
    </message>
    <message>
        <source>Pull request created successfully.&lt;br&gt;Do you want to open it in your web browser?&lt;br&gt;&lt;br&gt;URL: {url}</source>
        <translation>已成功建立拉取請求。 &lt;br&gt;您想在網頁瀏覽器中開啟它嗎？ &lt;br&gt;&lt;br&gt;URL：{url}</translation>
    </message>
    <message>
        <source>The changes were pushed to your fork successfully, but the pull request creation failed.&lt;br&gt;&lt;br&gt;You can manually create a pull request on GitHub.&lt;br&gt;&lt;br&gt;Error: {error}</source>
        <translation>變更已成功推送到您的分支，但拉取請求建立失敗。 &lt;br&gt;&lt;br&gt;您可以在 GitHub 上手動建立拉取請求。 &lt;br&gt;&lt;br&gt;錯誤：{error}</translation>
    </message>
    <message>
        <source>Are you sure you want to upload the Community Rules database to GitHub?</source>
        <translation>你確定要將社區規則資料庫上傳到 GitHub 嗎？</translation>
    </message>
    <message>
        <source>{count} repositories were updated with their latest commits:</source>
        <translation>{count} 個倉庫已更新到最新提交：</translation>
    </message>
    <message>
        <source>Updating databases...</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to update databases</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Database updates finished</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>MainWindow</name>
    <message>
        <source>Refresh</source>
        <translation>重新整理</translation>
    </message>
    <message>
        <source>Clear</source>
        <translation>清空</translation>
    </message>
    <message>
        <source>Restore</source>
        <translation>恢復</translation>
    </message>
    <message>
        <source>Sort</source>
        <translation>排序</translation>
    </message>
    <message>
        <source>Save</source>
        <translation>保存</translation>
    </message>
    <message>
        <source>Save (unsaved changes)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Run</source>
        <translation>運行</translation>
    </message>
    <message>
        <source>Main Content</source>
        <translation>主介面</translation>
    </message>
    <message>
        <source>File Search</source>
        <translation>文件搜索</translation>
    </message>
    <message>
        <source>Troubleshooting</source>
        <translation>故障排除</translation>
    </message>
    <message>
        <source>Steam Client Integration</source>
        <translation>Steam 客戶端集成</translation>
    </message>
    <message>
        <source>&lt;h3&gt;Would you like to enable Steam Client Integration for this instance?&lt;/h3&gt;</source>
        <translation>&lt;h3&gt;你是否希望為此實例啟用 Steam 客戶端集成？&lt;/h3&gt;</translation>
    </message>
    <message>
        <source>ACF Log Reader</source>
        <translation>更新日誌</translation>
    </message>
    <message>
        <source>This will allow you to use RimSort features that require the Steam Client. This includes, among other things, unsubscribing from workshop mods and opening workshop links via the Steam Client. 
                &lt;br&gt;&lt;br&gt;
                You can change this in the settings under the Advanced tab.</source>
        <translation>這將允許你使用需要 Steam 客戶端的 RimSort 功能。這包括但不限於通過 Steam 客戶端取消訂閱工作坊模組和開啟工作坊鏈接。
                &lt;br&gt;&lt;br&gt;
                你可以在設置的高級選項卡中更改此設置。</translation>
    </message>
    <message>
        <source>Player Log</source>
        <translation>遊戲日誌</translation>
    </message>
    <message>
        <source>RimSort {version} is available. Click to update.</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>MenuBar</name>
    <message>
        <source>File</source>
        <translation>文件</translation>
    </message>
    <message>
        <source>Open Mod List…</source>
        <translation>開啟模組列表</translation>
    </message>
    <message>
        <source>Save Mod List As…</source>
        <translation>保存模組列表</translation>
    </message>
    <message>
        <source>Import</source>
        <translation>導入</translation>
    </message>
    <message>
        <source>To Rentry.co…</source>
        <translation>導出到 Rentry.co</translation>
    </message>
    <message>
        <source>RimSort</source>
        <translation>RimSort</translation>
    </message>
    <message>
        <source>RimWorld</source>
        <translation>RimWorld</translation>
    </message>
    <message>
        <source>Root Directory</source>
        <translation>根目錄</translation>
    </message>
    <message>
        <source>Config Directory</source>
        <translation>配置目錄</translation>
    </message>
    <message>
        <source>From Rentry.co</source>
        <translation>從 Rentry.co 導入</translation>
    </message>
    <message>
        <source>Append Mod List…</source>
        <translation>Append Mod List…</translation>
    </message>
    <message>
        <source>From Workshop collection</source>
        <translation>從 工作坊合集 導入</translation>
    </message>
    <message>
        <source>Export</source>
        <translation>導出</translation>
    </message>
    <message>
        <source>To Clipboard…</source>
        <translation>導出到 剪切板</translation>
    </message>
    <message>
        <source>Mod List History…</source>
        <translation>模組列表歷史記錄...</translation>
    </message>
    <message>
        <source>Open...</source>
        <translation>開啟</translation>
    </message>
    <message>
        <source>Logs Directory</source>
        <translation>日誌目錄</translation>
    </message>
    <message>
        <source>Local Mods Directory</source>
        <translation>本地模組目錄</translation>
    </message>
    <message>
        <source>Steam Mods Directory</source>
        <translation>Steam 模組目錄</translation>
    </message>
    <message>
        <source>Settings…</source>
        <translation>設置</translation>
    </message>
    <message>
        <source>Exit</source>
        <translation>退出</translation>
    </message>
    <message>
        <source>Edit</source>
        <translation>編輯</translation>
    </message>
    <message>
        <source>Cut</source>
        <translation>剪切</translation>
    </message>
    <message>
        <source>Copy</source>
        <translation>複製</translation>
    </message>
    <message>
        <source>Paste</source>
        <translation>粘貼</translation>
    </message>
    <message>
        <source>Rule Editor…</source>
        <translation>規則編輯器</translation>
    </message>
    <message>
        <source>Ignore JSON Editor…</source>
        <translation>忽略 JSON 編輯器...</translation>
    </message>
    <message>
        <source>Auto-add Translations</source>
        <translation>自動新增翻譯</translation>
    </message>
    <message>
        <source>View</source>
        <translation>看法</translation>
    </message>
    <message>
        <source>Show Translation Status</source>
        <translation>顯示翻譯狀態</translation>
    </message>
    <message>
        <source>Download</source>
        <translation>下載</translation>
    </message>
    <message>
        <source>Download RimWorld Version</source>
        <translation>下載環世界版本</translation>
    </message>
    <message>
        <source>Add Git Mod</source>
        <translation>添加 Git 模組</translation>
    </message>
    <message>
        <source>Add Zip Mod</source>
        <translation>添加 Zip 模組</translation>
    </message>
    <message>
        <source>Browse Workshop</source>
        <translation>瀏覽工作坊</translation>
    </message>
    <message>
        <source>Update Workshop Mods</source>
        <translation>更新工作坊模組</translation>
    </message>
    <message>
        <source>Update Git Mods</source>
        <translation>更新 Git 模組</translation>
    </message>
    <message>
        <source>GitHub Mods</source>
        <translation>GitHub 模組</translation>
    </message>
    <message>
        <source>Verify Game Files</source>
        <translation>驗證遊戲文件</translation>
    </message>
    <message>
        <source>Instances</source>
        <translation>實例</translation>
    </message>
    <message>
        <source>Current: &quot;Default&quot;</source>
        <translation>目前：預設</translation>
    </message>
    <message>
        <source>Backup Instance…</source>
        <translation>備份實例</translation>
    </message>
    <message>
        <source>Restore Instance…</source>
        <translation>恢復實例</translation>
    </message>
    <message>
        <source>Clone Instance…</source>
        <translation>克隆實例</translation>
    </message>
    <message>
        <source>Create Instance…</source>
        <translation>創建實例</translation>
    </message>
    <message>
        <source>Delete Instance…</source>
        <translation>刪除實例</translation>
    </message>
    <message>
        <source>Textures</source>
        <translation>紋理</translation>
    </message>
    <message>
        <source>Optimize Textures</source>
        <translation>優化紋理</translation>
    </message>
    <message>
        <source>Delete .dds Textures</source>
        <translation>刪除 .dds 紋理</translation>
    </message>
    <message>
        <source>Update</source>
        <translation>更新</translation>
    </message>
    <message>
        <source>RimSort Wiki…</source>
        <translation>RimSort Wiki</translation>
    </message>
    <message>
        <source>Check for Updates…</source>
        <translation>檢查更新</translation>
    </message>
    <message>
        <source>Reset Warning Toggles</source>
        <translation>重置警告狀態</translation>
    </message>
    <message>
        <source>Check for Updates on Startup</source>
        <translation>啟動時檢查更新</translation>
    </message>
    <message>
        <source>Help</source>
        <translation>幫助</translation>
    </message>
    <message>
        <source>RimSort GitHub…</source>
        <translation>RimSort GitHub</translation>
    </message>
    <message>
        <source>From Save file…</source>
        <translation>從 遊戲存檔導入</translation>
    </message>
    <message>
        <source>Reset Mod Colors</source>
        <translation>重置模組顏色</translation>
    </message>
</context>
<context>
    <name>MenuBarController</name>
    <message>
        <source>Current: {current_instance}</source>
        <translation>目前：{current_instance}</translation>
    </message>
    <message>
        <source>Verify Game Files</source>
        <translation>驗證遊戲文件</translation>
    </message>
    <message>
        <source>Are you sure you want to verify RimWorld&apos;s game files through Steam?&lt;br&gt;&lt;br&gt;This process cannot be canceled once it has started.</source>
        <translation>您确定要通过 Steam 验证 RimWorld 的游戏文件吗？ &lt;br&gt;&lt;br&gt;此程序一旦開始就無法取消。</translation>
    </message>
</context>
<context>
    <name>MetadataController</name>
    <message>
        <source>RimSort could not read or validate ModsConfig.xml.</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>MissingDependenciesDialog</name>
    <message>
        <source>Showing dependencies of your active mods.
Select which missing dependencies to add to your active mods list.</source>
        <translation>顯示您的活動模組的依賴關係。
選擇要新增至活動 mod 清單中的缺少的依賴項。</translation>
    </message>
    <message>
        <source>Show satisfied dependencies</source>
        <translation>顯示滿意的依賴關係</translation>
    </message>
    <message>
        <source>Show dependencies that are already fulfilled, in addition to missing ones</source>
        <translation>除了缺少的依賴項之外，還顯示已滿足的依賴項</translation>
    </message>
    <message>
        <source>Select All</source>
        <translation>全選</translation>
    </message>
    <message>
        <source>Add Selected &amp;&amp; Sort</source>
        <translation>添加並排序</translation>
    </message>
    <message>
        <source>Sort Without Adding</source>
        <translation>僅排序</translation>
    </message>
    <message>
        <source>No dependencies found for any active mod.</source>
        <translation>未找到任何活動模組的依賴項。</translation>
    </message>
    <message>
        <source>&lt;b&gt;Summary:&lt;/b&gt; {total_deps} total dependencies across {mods_with_deps} mods — ✅ {total_satisfied} fulfilled, ⚠️ {total_missing} missing ({total_local} local, {total_download} download) across {total_missing_per_mod} mod(s)</source>
        <translation>&lt;b&gt;摘要：&lt;/b&gt; {mods_with_deps} 個 mod 中的總依賴項為 {total_deps} — ✅ {total_satisfied} 已滿足，⚠️ {total_missing} 缺少（{total_local} 本地，{total_download} 下載）（ 下載）（ 個） {total_missing_per_mod}</translation>
    </message>
    <message>
        <source>&lt;b&gt;Summary:&lt;/b&gt; {total_deps} total dependencies across {mods_with_deps} mods — ✅ All {total_satisfied} dependencies fulfilled</source>
        <translation>&lt;b&gt;摘要：&lt;/b&gt; {mods_with_deps} mods 中的總依賴項為 {total_deps} — ✅ 滿足所有 {total_satisfied} 依賴項</translation>
    </message>
    <message>
        <source>  ✅ Satisfied: </source>
        <translation>✅ 滿意：</translation>
    </message>
    <message>
        <source>Available locally - add to active list</source>
        <translation>本地可用 - 新增到活動列表</translation>
    </message>
    <message>
        <source>Needs to be downloaded - requires SteamCMD</source>
        <translation>需要下載 - 需要SteamCMD</translation>
    </message>
    <message>
        <source>Open Workshop</source>
        <translation>開放工作坊</translation>
    </message>
    <message>
        <source>Download</source>
        <translation>下載</translation>
    </message>
    <message>
        <source>Workshop ID not found — open Workshop to find manually</source>
        <translation>Workshop ID not found — open Workshop to find manually</translation>
    </message>
    <message>
        <source>
All dependencies are satisfied. No missing dependencies found.</source>
        <translation>所有依賴關係均已滿足。沒有發現缺失的依賴項。</translation>
    </message>
    <message>
        <source>Dependency Manager</source>
        <translation>依賴管理</translation>
    </message>
</context>
<context>
    <name>MissingModPropertiesPanel</name>
    <message>
        <source>RimSort - Mods with Missing Properties</source>
        <translation>RimSort - 缺少屬性的 Mod</translation>
    </message>
    <message>
        <source>Mods with Missing Properties detected!</source>
        <translation>檢測到缺少屬性的模組！</translation>
    </message>
    <message>
        <source>The following mods are missing important properties that may cause issues:

• Missing Package ID: Mods without a valid Package ID in About.xml may have dependency and compatibility issues.
• Missing Publish Field ID: Workshop mods without a Publish Field ID may not support redownloads and update checking.

Please contact the mod authors to add these properties to their mods.</source>
        <translation>以下模組缺少可能導致問題的重要屬性：

• 缺少包ID：About.xml 中沒有有效包ID 的Mod 可能存在依賴性和兼容性問題。
• 缺少發布字段ID：沒有發布字段ID 的創意工坊模組可能不支持重新下載和更新檢查。

請聯繫模組作者將這些屬性添加到他們的模組中。</translation>
    </message>
    <message>
        <source>Delete Mods</source>
        <translation>刪除模組</translation>
    </message>
    <message>
        <source>Add to Ignore List</source>
        <translation>添加到忽略列表</translation>
    </message>
</context>
<context>
    <name>MissingModsPrompt</name>
    <message>
        <source>RimSort - Missing mods found</source>
        <translation>RimSort - 找到缺失的模組</translation>
    </message>
    <message>
        <source>There are mods missing from the active mods list!</source>
        <translation>啟用模組列表中缺少一些模組</translation>
    </message>
    <message>
        <source># Variants</source>
        <translation># 版本</translation>
    </message>
    <message>
        <source>Download with SteamCMD</source>
        <translation>使用 SteamCMD 下載</translation>
    </message>
    <message>
        <source>Download with Steam client</source>
        <translation>使用 Steam 客戶端下載</translation>
    </message>
    <message>
        <source>
User-configured SteamDB database was queried. The following table displays mods available for download from Steam. 

Rimworld mods on Steam Workshop that share a packageId are &quot;variants&quot;. Please keep this in mind before downloading. 

Please select your preferred mod variant in the table below. You can also open each variant in Steam/Web browser to verify.</source>
        <translation>
已查詢用戶配置的 SteamDB 資料庫。下表顯示了可以從 Steam 下載的模組。

Steam Workshop 上的 RimWorld 模組如果共享相同的 包名，則為 &apos;變體&apos;。在下載之前，請注意這一點。

請選擇你在下表中偏好的 模組變體。你也可以在 Steam 或網頁瀏覽器中開啟每個變體進行驗證。&quot;</translation>
    </message>
</context>
<context>
    <name>ModDeletionMenu</name>
    <message>
        <source>Delete optimized textures (.dds files only)</source>
        <translation>刪除紋理（刪除 .dds 紋理）</translation>
    </message>
    <message>
        <source>RimSort</source>
        <translation>RimSort</translation>
    </message>
    <message>
        <source>Mod directory was not empty. Please close all programs accessing files or subfolders in the directory (including your file manager) and try again.</source>
        <translation>模組目錄不為空。請關閉所有訪問文件或子資料夾的程序（包括你的文件管理器）並重試。</translation>
    </message>
    <message>
        <source>Unable to delete mod</source>
        <translation>無法刪除模組</translation>
    </message>
    <message>
        <source>Delete mod completely</source>
        <translation>刪除模組</translation>
    </message>
    <message>
        <source>Delete mod (keep .dds textures)</source>
        <translation>刪除模組（保留 .dds 紋理）</translation>
    </message>
    <message>
        <source>Delete mod and unsubscribe from Steam</source>
        <translation>刪除模組並使用 Steam 取消訂閱</translation>
    </message>
    <message>
        <source>Delete mod and resubscribe using Steam</source>
        <translation>刪除模組並使用 Steam 重新訂閱</translation>
    </message>
    <message>
        <source>An OS error occurred while deleting the mod.</source>
        <translation>刪除模組時發生操作系統錯誤。</translation>
    </message>
    <message>
        <source>No mods selected</source>
        <translation>未選擇任何模組</translation>
    </message>
    <message>
        <source>Confirm Complete Deletion</source>
        <translation>確認完全刪除</translation>
    </message>
    <message>
        <source>Please select at least one mod to process.</source>
        <translation>請至少選擇一個模組進行處理。</translation>
    </message>
    <message>
        <source>Confirm DDS Deletion</source>
        <translation>確認刪除 DDS 紋理</translation>
    </message>
    <message>
        <source>Confirm Selective Deletion</source>
        <translation>確認選擇刪除</translation>
    </message>
    <message>
        <source>An error occurred while trying to {action} from Steam Workshop mods.</source>
        <translation>嘗試從 Steam Workshop 模組中 {action} 時發生錯誤。</translation>
    </message>
    <message>
        <source>Deletion options</source>
        <translation>刪除選項</translation>
    </message>
    <message>
        <source>Steam {action}</source>
        <translation>Steam {action}</translation>
    </message>
    <message>
        <source>{action} Error</source>
        <translation>{action} 錯誤</translation>
    </message>
    <message>
        <source>You have selected {selected_count} mod(s) for deletion.&lt;br&gt;{steam_count} of these are Steam Workshop mods that will also be {action_past}.</source>
        <translation>您已選擇刪除 {selected_count} 個 mod。 &lt;br&gt;其中 {steam_count} 個是 Steam 創意工坊 mod，也會是 {action_past}。</translation>
    </message>
    <message>
        <source>&lt;br&gt;This operation will:&lt;br&gt;• Delete the selected mod directories from your filesystem&lt;br&gt;• {action_capitalized} Steam Workshop mods from your Steam account&lt;br&gt;&lt;br&gt;Do you want to proceed?</source>
        <translation>&lt;br&gt;此操作將：&lt;br&gt;• 從您的檔案系統中刪除選定的模組目錄&lt;br&gt;• 從您的 Steam 帳戶中刪除 {action_capitalized} Steam 創意工坊模組&lt;br&gt;&lt;br&gt;您想繼續嗎？</translation>
    </message>
    <message>
        <source>unsubscribe</source>
        <translation>取消訂閱</translation>
    </message>
    <message>
        <source>resubscribe</source>
        <translation>重新訂閱</translation>
    </message>
    <message>
        <source>unsubscribed</source>
        <translation>已取消訂閱</translation>
    </message>
    <message>
        <source>resubscribed</source>
        <translation>已重新訂閱</translation>
    </message>
    <message>
        <source>Successfully deleted {result.success_count} selected mods.</source>
        <translation>成功刪除{result.success_count}選定的mod。</translation>
    </message>
    <message>
        <source>Deletion Incomplete</source>
        <translation>刪除不完整</translation>
    </message>
    <message>
        <source>Failed to delete {result.failed_count} mod(s). Check logs for details.</source>
        <translation>無法刪除{result.failed_count} mod（s）。檢查日誌以獲取詳細資訊。</translation>
    </message>
    <message>
        <source>{error_message} occurred at {path} with error code {error_code}.</source>
        <translation>發生在帶有錯誤代碼{error_code}的。 {error_message} {path}</translation>
    </message>
    <message>
        <source>You have selected {selected_count} mod(s) for complete deletion.</source>
        <translation>您已經選擇了{selected_count} mod（s）以進行完整的刪除。</translation>
    </message>
    <message>
        <source>&lt;br&gt;This operation will permanently delete the selected mod directories from the filesystem.&lt;br&gt;&lt;br&gt;Do you want to proceed?</source>
        <translation>&lt;br&gt;此操作將從檔案系統永久刪除選取的 mod 目錄。 &lt;br&gt;&lt;br&gt;您想繼續嗎？</translation>
    </message>
    <message>
        <source>You have selected {selected_count} mod(s) for DDS texture deletion.</source>
        <translation>您已經選擇了DDS紋理刪除的{selected_count} mod（s）。</translation>
    </message>
    <message>
        <source>&lt;br&gt;This operation will only delete optimized textures (.dds files) from the selected mods.&lt;br&gt;&lt;br&gt;Do you want to proceed?</source>
        <translation>&lt;br&gt;此操作只會從選取的模組中刪除最佳化的紋理（.dds 檔案）。 &lt;br&gt;&lt;br&gt;您想繼續嗎？</translation>
    </message>
    <message>
        <source>You have selected {selected_count} mod(s) for selective deletion.</source>
        <translation>您已經選擇了{selected_count} mod（s）作為選擇性刪除。</translation>
    </message>
    <message>
        <source>&lt;br&gt;This operation will delete all mod files except for .dds texture files.&lt;br&gt;The .dds files will be preserved.&lt;br&gt;&lt;br&gt;Do you want to proceed?</source>
        <translation>&lt;br&gt;此操作將刪除除 .dds 紋理檔案之外的所有 Mod 檔案。 &lt;br&gt;.dds 檔案將會保留。 &lt;br&gt;&lt;br&gt;您想繼續嗎？</translation>
    </message>
    <message>
        <source>Successfully initiated {action} from {len} Steam Workshop mod(s).&lt;br&gt;The process may take a few moments to complete.</source>
        <translation>已從 {len} 個 Steam 創意工坊模組成功啟動 {action}。 &lt;br&gt;該過程可能需要一些時間才能完成。</translation>
    </message>
    <message>
        <source>Confirm Deletion and {action_capitalized}</source>
        <translation>確認刪除和{action_capitalized}</translation>
    </message>
    <message>
        <source>Unknown error</source>
        <translation>未知錯誤</translation>
    </message>
</context>
<context>
    <name>ModInfoPanel</name>
    <message>
        <source>Name:</source>
        <translation>姓名：</translation>
    </message>
    <message>
        <source>Summary:</source>
        <translation>概括：</translation>
    </message>
    <message>
        <source>PackageID:</source>
        <translation>包裹ID:</translation>
    </message>
    <message>
        <source>Authors:</source>
        <translation>作者：</translation>
    </message>
    <message>
        <source>Tags:</source>
        <translation>標籤：</translation>
    </message>
    <message>
        <source>Mod Version:</source>
        <translation>模組版本：</translation>
    </message>
    <message>
        <source>Supported Version:</source>
        <translation>支持版本：</translation>
    </message>
    <message>
        <source>Folder Size:</source>
        <translation>文件夾大小：</translation>
    </message>
    <message>
        <source>Path:</source>
        <translation>小路：</translation>
    </message>
    <message>
        <source>Steam URL:</source>
        <translation>蒸汽網址：</translation>
    </message>
    <message>
        <source>GitHub:</source>
        <translation>GitHub：</translation>
    </message>
    <message>
        <source>Version:</source>
        <translation>版本：</translation>
    </message>
    <message>
        <source>Last Touched:</source>
        <translation>最後一次接觸：</translation>
    </message>
    <message>
        <source>Filesystem Modified:</source>
        <translation>文件系統修改：</translation>
    </message>
    <message>
        <source>Workshop Times:</source>
        <translation>工作坊時間：</translation>
    </message>
    <message>
        <source>Welcome to RimSort!</source>
        <translation>歡迎來到 RimSort！</translation>
    </message>
    <message>
        <source>Put your personal mod notes here!</source>
        <translation>將您的個人修改筆記放在這裡！</translation>
    </message>
    <message>
        <source>(Update available)</source>
        <translation>（有更新）</translation>
    </message>
    <message>
        <source>None</source>
        <translation>沒有任何</translation>
    </message>
    <message>
        <source>Calculating...</source>
        <translation>正在計算...</translation>
    </message>
</context>
<context>
    <name>ModListItemInner</name>
    <message>
        <source>Contains custom C# assemblies (custom code)</source>
        <translation>包含自定義 C# 程序集（自定義代碼）</translation>
    </message>
    <message>
        <source>Contains custom content (textures / XML)</source>
        <translation>包含自定義內容（紋理 / XML）</translation>
    </message>
    <message>
        <source>Local mod that contains a git repository</source>
        <translation>包含 git 存儲庫的本地模組</translation>
    </message>
    <message>
        <source>Local mod that can be used with SteamCMD</source>
        <translation>可以與 SteamCMD 一起使用的本地模組</translation>
    </message>
    <message>
        <source>Official RimWorld content by Ludeon Studios</source>
        <translation>Ludeon Studios 官方的 RimWorld 內容</translation>
    </message>
    <message>
        <source>Installed locally</source>
        <translation>本地安裝</translation>
    </message>
    <message>
        <source>Subscribed via Steam</source>
        <translation>通過 Steam 訂閱</translation>
    </message>
    <message>
        <source>Translation available - This mod has a translation or is already localized</source>
        <translation>提供翻譯 - 該模組有翻譯或已經在地化</translation>
    </message>
    <message>
        <source>No translation found - This mod does not have a translation installed</source>
        <translation>找不到翻譯 - 該模組未安裝翻譯</translation>
    </message>
    <message>
        <source>Updated {time_ago}. Click to open the Workshop changelog.</source>
        <translation>更新於 {time_ago}。點擊以開啟創意工坊變更日誌。</translation>
    </message>
    <message>
        <source>Recently updated</source>
        <translation>最近更新</translation>
    </message>
    <message>
        <source>Not in latest save</source>
        <translation>不在最新存檔中</translation>
    </message>
    <message>
        <source>In latest save</source>
        <translation>在最新存檔中</translation>
    </message>
</context>
<context>
    <name>ModListWidget</name>
    <message>
        <source>Open folder</source>
        <translation>開啟資料夾</translation>
    </message>
    <message>
        <source>Change mod symbol</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Reset mod symbol</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Add new tags...</source>
        <translation>新增標籤...</translation>
    </message>
    <message>
        <source>Replace all tags...</source>
        <translation>替換所有標籤...</translation>
    </message>
    <message>
        <source>Remove all tags</source>
        <translation>刪除所有標籤</translation>
    </message>
    <message>
        <source>Open URL in browser</source>
        <translation>在 瀏覽器 中開啟模組頁面</translation>
    </message>
    <message>
        <source>Copy URL to clipboard</source>
        <translation>複製 模組鏈接 到剪切板</translation>
    </message>
    <message>
        <source>Open mod in Steam</source>
        <translation>在 Steam 中開啟模組介面</translation>
    </message>
    <message>
        <source>Convert local mod to SteamCMD</source>
        <translation>將本地模組轉換為 Steamcmd 模組</translation>
    </message>
    <message>
        <source>Convert SteamCMD mod to local</source>
        <translation>將 Steam 模組轉換為本地模組</translation>
    </message>
    <message>
        <source>Re-download mod with SteamCMD</source>
        <translation>使用 Steamcmd 重新下載</translation>
    </message>
    <message>
        <source>Update mod with git</source>
        <translation>使用 Git 更新模組</translation>
    </message>
    <message>
        <source>Convert Steam mod to local</source>
        <translation>將 Steam 模組轉換為本地模組</translation>
    </message>
    <message>
        <source>Re-subscribe mod with Steam</source>
        <translation>重新訂閱 Steam 模組</translation>
    </message>
    <message>
        <source>Unsubscribe mod with Steam</source>
        <translation>取消訂閱 Steam 模組</translation>
    </message>
    <message>
        <source>Remove mod from SteamDB blacklist</source>
        <translation>將模組從 SteamDB 黑名單中移除</translation>
    </message>
    <message>
        <source>Add mod to SteamDB blacklist</source>
        <translation>將模組添加到 SteamDB 黑名單</translation>
    </message>
    <message>
        <source>Copy packageId to clipboard</source>
        <translation>複製 包名 到剪切板</translation>
    </message>
    <message>
        <source>Edit mod with Rule Editor</source>
        <translation>使用規則編輯器編輯模組</translation>
    </message>
    <message>
        <source>Toggle warning</source>
        <translation>啟用/禁用警告</translation>
    </message>
    <message>
        <source>Find translations</source>
        <translation>尋找翻譯</translation>
    </message>
    <message>
        <source>Open folder(s)</source>
        <translation>開啟資料夾</translation>
    </message>
    <message>
        <source>Change mod symbols</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Reset mod symbols</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Open URL(s) in browser</source>
        <translation>在 瀏覽器 中開啟模組</translation>
    </message>
    <message>
        <source>Convert local mod(s) to SteamCMD</source>
        <translation>將本地模組轉換為 Steamcmd 模組</translation>
    </message>
    <message>
        <source>Convert SteamCMD mod(s) to local</source>
        <translation>將 SteamCMD 模組轉換為本地模組</translation>
    </message>
    <message>
        <source>Re-download mod(s) with SteamCMD</source>
        <translation>使用 Steamcmd 重新下載模組</translation>
    </message>
    <message>
        <source>Update mod(s) with git</source>
        <translation>使用 Git 更新模組</translation>
    </message>
    <message>
        <source>Toggle warning(s)</source>
        <translation>啟用/禁用警告</translation>
    </message>
    <message>
        <source>Convert Steam mod(s) to local</source>
        <translation>將 Steam 模組轉換為本地模組</translation>
    </message>
    <message>
        <source>Re-subscribe mod(s) with Steam</source>
        <translation>重新訂閱 Steam 模組</translation>
    </message>
    <message>
        <source>Unsubscribe mod(s) with Steam</source>
        <translation>取消訂閱 Steam 模組</translation>
    </message>
    <message>
        <source>Tags</source>
        <translation>標籤</translation>
    </message>
    <message>
        <source>Miscellaneous options</source>
        <translation>其他選項</translation>
    </message>
    <message>
        <source>Clipboard options</source>
        <translation>剪切板選項</translation>
    </message>
    <message>
        <source>Workshop mods options</source>
        <translation>工作坊模組選項</translation>
    </message>
    <message>
        <source>Add divider here</source>
        <translation>在此新增分隔線</translation>
    </message>
    <message>
        <source>Add Divider</source>
        <translation>新增分隔線</translation>
    </message>
    <message>
        <source>Divider name:</source>
        <translation>分音器名稱：</translation>
    </message>
    <message>
        <source>Are you sure?</source>
        <translation>你確定嗎？</translation>
    </message>
    <message>
        <source>You have selected {len} git mods to be updated.</source>
        <translation>你選擇了 {len} 個 git 模組進行更新。</translation>
    </message>
    <message>
        <source>Do you want to proceed?</source>
        <translation>你想要繼續嗎？</translation>
    </message>
    <message>
        <source>You have selected {len} mods for deletion + re-download.</source>
        <translation>你選擇了 {len} 個模組進行刪除和重新下載。</translation>
    </message>
    <message>
        <source>You have selected {len} mods for unsubscribe.</source>
        <translation>你選擇了 {len} 個模組進行取消訂閱。</translation>
    </message>
    <message>
        <source>
Waylith provides compatibility stubs for 1.6</source>
        <translation>
Waylith 提供 1.6 的兼容性存根</translation>
    </message>
    <message>
        <source>Startup impact: {time}</source>
        <translation>啟動影響：{time}</translation>
    </message>
    <message>
        <source>Off-thread (loading screen): {time}</source>
        <translation>線程外（加載畫面）：{time}</translation>
    </message>
    <message>
        <source>Measured {datetime} — total game startup: {time}</source>
        <translation>測量的 {datetime} - 遊戲啟動總時間：{time}</translation>
    </message>
    <message>
        <source>Measured {datetime}</source>
        <translation>測量的 {datetime}</translation>
    </message>
    <message>
        <source>Database not available</source>
        <translation>資料庫不可用</translation>
    </message>
    <message>
        <source>Steam Workshop metadata database is not loaded. Please build the database first using the Database Builder.</source>
        <translation>Steam 創意工坊元資料資料庫未載入。請先使用資料庫產生器建立資料庫。</translation>
    </message>
    <message>
        <source>No translations found</source>
        <translation>沒有找到翻譯</translation>
    </message>
    <message>
        <source>No translation mods were found for this mod in the Steam Workshop database.</source>
        <translation>在 Steam 創意工坊資料庫中找不到此模組的翻譯模組。</translation>
    </message>
    <message>
        <source>Select Translation</source>
        <translation>選擇翻譯</translation>
    </message>
    <message>
        <source>Found {count} translation(s). Select one to open:</source>
        <translation>找到 {count} 翻譯。選擇一項開啟：</translation>
    </message>
    <message>
        <source>Open</source>
        <translation>打開</translation>
    </message>
    <message>
        <source>Cancel</source>
        <translation>取消</translation>
    </message>
    <message>
        <source>Change mod colors</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Reset mod colors</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>&lt;br&gt;This operation will recursively delete all mod files, except for .dds textures found, and attempt to re-download the mods via SteamCMD. Do you want to proceed?</source>
        <translation>&lt;br&gt;此操作將遞歸刪除所有 mod 檔案（找到的 .dds 紋理除外），並嘗試透過 SteamCMD 重新下載 mod。您想繼續嗎？</translation>
    </message>
    <message>
        <source>You have selected {len} mods for resubscribe:(unsubscribe + subscribe).</source>
        <translation>您已選擇 {len} 個 mod 進行重新訂閱：（取消訂閱 + 訂閱）。</translation>
    </message>
    <message>
        <source>Add comment</source>
        <translation>添加備註</translation>
    </message>
    <message>
        <source>Enter a comment providing your reasoning for wanting to blacklist this mod: </source>
        <translation>輸入你的備註，提供你添加此模組到黑名單的原因：</translation>
    </message>
    <message>
        <source>Unable to add to blacklist</source>
        <translation>無法添加到黑名單</translation>
    </message>
    <message>
        <source>Comment was not provided or entry was cancelled. Comments are REQUIRED for this action!</source>
        <translation>未提供備註或條目已取消。此操作必須提供備註！</translation>
    </message>
    <message>
        <source>This will remove the selected mod, </source>
        <translation>這將會移除所有選擇的模組</translation>
    </message>
    <message>
        <source>Replace tags</source>
        <translation>替換標籤</translation>
    </message>
    <message>
        <source>Add tags</source>
        <translation>添加標籤</translation>
    </message>
    <message>
        <source>Rename divider</source>
        <translation>重新命名分隔線</translation>
    </message>
    <message>
        <source>Expand</source>
        <translation>擴張</translation>
    </message>
    <message>
        <source>Collapse</source>
        <translation>坍塌</translation>
    </message>
    <message>
        <source>Delete divider</source>
        <translation>刪除分隔線</translation>
    </message>
    <message>
        <source>Rename Divider</source>
        <translation>重新命名分隔線</translation>
    </message>
    <message>
        <source>New name:</source>
        <translation>新名稱：</translation>
    </message>
    <message>
        <source>
Missing Dependencies:</source>
        <translation>
缺少依賴：</translation>
    </message>
    <message>
        <source>
Incompatibilities:</source>
        <translation>
不兼容：</translation>
    </message>
    <message>
        <source>
Incompatible (per other mod&apos;s rules):</source>
        <translation>不相容（根據其他模組的規則）：</translation>
    </message>
    <message>
        <source>
Should be Loaded After:</source>
        <translation>
應在以下模組之後加載：</translation>
    </message>
    <message>
        <source>
Should be Loaded Before:</source>
        <translation>
應在以下模組之前加載：</translation>
    </message>
    <message>
        <source>
Mod and Game Version Mismatch</source>
        <translation>
模組和遊戲版本不匹配</translation>
    </message>
    <message>
        <source>
An alternative updated mod is recommended:
{alternative}</source>
        <translation>
推薦一個替代的更新模組：
{alternative}</translation>
    </message>
    <message>
        <source>Change mod color</source>
        <translation>更改模組顏色</translation>
    </message>
    <message>
        <source>Reset mod color</source>
        <translation>重置模組顏色</translation>
    </message>
    <message>
        <source>&lt;br&gt;This operation will potentially delete .dds textures leftover. Steam is unreliable for this. Do you want to proceed?</source>
        <translation>&lt;br&gt;此操作可能會刪除剩餘的 .dds 紋理。 Steam對此並不可靠。您想繼續嗎？</translation>
    </message>
    <message>
        <source>&lt;br&gt;Do you want to proceed?</source>
        <translation>&lt;br&gt;您想繼續嗎？</translation>
    </message>
    <message>
        <source>
Alternative Dependencies:</source>
        <translation>替代依賴：</translation>
    </message>
    <message>
        <source>Open folder in text editor</source>
        <translation>在文本編輯器中開啟資料夾</translation>
    </message>
    <message>
        <source>Open folder(s) in text editor</source>
        <translation>文本編輯器中的開啟資料夾</translation>
    </message>
</context>
<context>
    <name>ModernModInfoPanel</name>
    <message>
        <source>No incompatibilities detected</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Incompatible with: {names}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Declared incompatible by other mods: {names}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Mod Information</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Notes</source>
        <translation type="unfinished">筆記</translation>
    </message>
    <message>
        <source>Description</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>URL:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Click to open: {link}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Incompatibilities</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>ModernModsTable</name>
    <message>
        <source>All Mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort&apos;s bundled warnings, incompatibilities and errors</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The game versions a mod was made for, newest first, with RimSort&apos;s warning where this game is not among them</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Uncategorized</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Symbol: {name}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Category: {name}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Version mismatch detected</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Supported Versions: {versions}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Not specified</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>None</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Not available</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Mod:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Supported Versions:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{active} active of {total}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Add category divider</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Change category divider color</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Match colors to categories</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Change category symbol</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Match symbols to categories</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Ignore an issue</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Categories</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Add mod to category</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Category name:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Version mismatch</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Missing dependencies</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Incompatibilities</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Load order</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Use this instead</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>ModlistHistoryPanel</name>
    <message>
        <source>Mod List History</source>
        <translation>模組列表歷史</translation>
    </message>
    <message>
        <source>Every save writes a snapshot of your mod list. Select a snapshot to compare it with the one before it, or hold Ctrl and select two snapshots to compare them directly.</source>
        <translation>每次儲存都會寫入您的模組清單的快照。選擇一個快照將其與先前的快照進行比較，或按住 Ctrl 並選擇兩個快照以直接進行比較。</translation>
    </message>
    <message>
        <source>Change</source>
        <translation>改變</translation>
    </message>
    <message>
        <source>Mod</source>
        <translation>模組</translation>
    </message>
    <message>
        <source>Restore Selected</source>
        <translation>恢復所選內容</translation>
    </message>
    <message>
        <source>Export Selected…</source>
        <translation>導出選定的...</translation>
    </message>
    <message>
        <source>Edit Note…</source>
        <translation>編輯註釋...</translation>
    </message>
    <message>
        <source>Open History Folder</source>
        <translation>打開歷史資料夾</translation>
    </message>
    <message>
        <source>Close</source>
        <translation>關閉</translation>
    </message>
    <message>
        <source>No snapshots yet</source>
        <translation>還沒有快照</translation>
    </message>
    <message>
        <source>Save your mod list to create one</source>
        <translation>儲存您的模組清單以建立一個</translation>
    </message>
    <message>
        <source>Oldest snapshot</source>
        <translation>最舊的快照</translation>
    </message>
    <message>
        <source>Nothing to compare against</source>
        <translation>沒有什麼好比較的</translation>
    </message>
    <message>
        <source>Comparing</source>
        <translation>比較</translation>
    </message>
    <message>
        <source>{old} → {new}</source>
        <translation>→  {old} {new}</translation>
    </message>
    <message>
        <source>No differences</source>
        <translation>沒有差異</translation>
    </message>
    <message>
        <source>Added to active ({n})</source>
        <translation>添加到活動 ({n})</translation>
    </message>
    <message>
        <source>Removed from active ({n})</source>
        <translation>已從活動狀態中刪除 ({n})</translation>
    </message>
    <message>
        <source>Reordered ({n})</source>
        <translation>重新排序 ({n})</translation>
    </message>
    <message>
        <source>Newly installed / disabled ({n})</source>
        <translation>新安裝/停用 ({n})</translation>
    </message>
    <message>
        <source>No longer installed ({n})</source>
        <translation>不再安裝 ({n})</translation>
    </message>
    <message>
        <source>Source: {src}</source>
        <translation>來源：{src}</translation>
    </message>
    <message>
        <source>Restore Mod List</source>
        <translation>恢復模組列表</translation>
    </message>
    <message>
        <source>Load the active mod list from this snapshot ({ts})?</source>
        <translation>從此快照 ({ts}) 載入活動模組清單？</translation>
    </message>
    <message>
        <source>This replaces the mods currently loaded in RimSort. Nothing is written to disk until you press Save.</source>
        <translation>這將替換目前在 RimSort 中載入的模組。在您按“儲存”之前，不會將任何內容寫入磁碟。</translation>
    </message>
    <message>
        <source>Restore</source>
        <translation>恢復</translation>
    </message>
    <message>
        <source>Restore failed</source>
        <translation>恢復失敗</translation>
    </message>
    <message>
        <source>Could not restore the selected snapshot.</source>
        <translation>無法恢復選定的快照。</translation>
    </message>
    <message>
        <source>Export snapshot</source>
        <translation>匯出快照</translation>
    </message>
    <message>
        <source>Export failed</source>
        <translation>匯出失敗</translation>
    </message>
    <message>
        <source>Could not write the snapshot file.</source>
        <translation>無法寫入快照檔案。</translation>
    </message>
    <message>
        <source>Snapshot Note</source>
        <translation>快照註釋</translation>
    </message>
    <message>
        <source>Note for {ts}:</source>
        <translation>{ts} 注意：</translation>
    </message>
    <message>
        <source>Could not save note</source>
        <translation>無法儲存筆記</translation>
    </message>
    <message>
        <source>The snapshot note could not be written.</source>
        <translation>無法寫入快照註解。</translation>
    </message>
</context>
<context>
    <name>ModsPanel</name>
    <message>
        <source>Hide Filter Disabled</source>
        <translation>隱藏篩選器已禁用</translation>
    </message>
    <message>
        <source>Active [0]</source>
        <translation>啟用 [0]</translation>
    </message>
    <message>
        <source>Tags</source>
        <translation>標籤</translation>
    </message>
    <message>
        <source>Show tags in mod list</source>
        <translation>在模組清單中顯示標籤</translation>
    </message>
    <message>
        <source>0 updated</source>
        <translation>0 更新</translation>
    </message>
    <message>
        <source>Click to only show recently updated mods</source>
        <translation>按一下僅顯示最近更新的模組</translation>
    </message>
    <message>
        <source>Workshop Updated</source>
        <translation>研討會已更新</translation>
    </message>
    <message>
        <source>{padding}{count} updated</source>
        <translation>{padding}{count} 已更新</translation>
    </message>
    <message>
        <source>Database not available</source>
        <translation>資料庫不可用</translation>
    </message>
    <message>
        <source>Steam Workshop metadata database is not loaded. Please build the database first using the Database Builder.</source>
        <translation>Steam 創意工坊元資料資料庫未載入。請先使用資料庫產生器建立資料庫。</translation>
    </message>
    <message>
        <source>No Translations Found</source>
        <translation>未找到翻譯</translation>
    </message>
    <message>
        <source>No applicable translation mods were found for your active mod list.</source>
        <translation>未找到適用於您的活動模組清單的翻譯模組。</translation>
    </message>
    <message>
        <source>Translations Added</source>
        <translation>新增翻譯</translation>
    </message>
    <message>
        <source>Successfully added {count} translation mods to the active list.</source>
        <translation>已成功將 {count} 個翻譯模組新增到活動清單中。</translation>
    </message>
    <message>
        <source>No New Translations</source>
        <translation>沒有新翻譯</translation>
    </message>
    <message>
        <source>All found translation mods are already active.</source>
        <translation>所有找到的翻譯模組都已處於活動狀態。</translation>
    </message>
    <message>
        <source>Hide Filter Enabled</source>
        <translation>隱藏篩選器已啟用</translation>
    </message>
    <message>
        <source>Inactive [0]</source>
        <translation>未啟用 [0]</translation>
    </message>
    <message>
        <source>Search by...</source>
        <translation>按...搜索</translation>
    </message>
    <message>
        <source>Name</source>
        <translation>名稱</translation>
    </message>
    <message>
        <source>PackageId</source>
        <translation>包名</translation>
    </message>
    <message>
        <source>Color</source>
        <translation>顏色</translation>
    </message>
    <message>
        <source>Notes</source>
        <translation>筆記</translation>
    </message>
    <message>
        <source>Author(s)</source>
        <translation>作者</translation>
    </message>
    <message>
        <source>PublishedFileId</source>
        <translation>發佈文件 ID</translation>
    </message>
    <message>
        <source>0 warnings</source>
        <translation>0 警告</translation>
    </message>
    <message>
        <source>Click to only show mods with warnings</source>
        <translation>點擊僅顯示有警告的模組</translation>
    </message>
    <message>
        <source>Click to only show mods with errors</source>
        <translation>點擊僅顯示有錯誤的模組</translation>
    </message>
    <message>
        <source>Check &quot;Use This Instead&quot; Database</source>
        <translation>檢查『改用此項』資料庫</translation>
    </message>
    <message>
        <source>Check Dependencies</source>
        <translation>檢查依賴項</translation>
    </message>
    <message>
        <source>Active</source>
        <translation>啟用</translation>
    </message>
    <message>
        <source>Inactive</source>
        <translation>未啟用</translation>
    </message>
    <message>
        <source>Version</source>
        <translation>版本</translation>
    </message>
    <message>
        <source>Sort inactive mods by</source>
        <translation>按以下方式排序未啟用的模組</translation>
    </message>
    <message>
        <source>Author</source>
        <translation>作者</translation>
    </message>
    <message>
        <source>Modified Time</source>
        <translation>修改時間</translation>
    </message>
    <message>
        <source>Folder Size</source>
        <translation>資料夾大小</translation>
    </message>
    <message>
        <source>Toggle sort order</source>
        <translation>切換排序順序</translation>
    </message>
    <message>
        <source>Desc</source>
        <translation>降序</translation>
    </message>
    <message>
        <source>Asc</source>
        <translation>升序</translation>
    </message>
    <message>
        <source>Calculating folder sizes...</source>
        <translation>正在計算資料夾大小...</translation>
    </message>
    <message>
        <source>0 new</source>
        <translation>0 新</translation>
    </message>
    <message>
        <source>Click to only show active mods not in latest save</source>
        <translation>點擊僅顯示未在最新存檔中的活動模組</translation>
    </message>
    <message>
        <source>{padding}{num} warning(s)</source>
        <translation>{padding}{num} 個警告</translation>
    </message>
    <message>
        <source>{padding}{num} error(s)</source>
        <translation>{padding}{num} 個錯誤</translation>
    </message>
    <message>
        <source>{padding}{count} new</source>
        <translation>{padding}{count} 新</translation>
    </message>
</context>
<context>
    <name>ModsPanelController</name>
    <message>
        <source>Confirm Resetting Warning Toggles</source>
        <translation>確認重置警告開關</translation>
    </message>
    <message>
        <source>Are you sure you want to reset all warning/error toggles?</source>
        <translation>您確定要重置所有警告/錯誤切換嗎？</translation>
    </message>
    <message>
        <source>Reset All</source>
        <translation>全部重置</translation>
    </message>
    <message>
        <source>Cancel</source>
        <translation>取消</translation>
    </message>
    <message>
        <source>Confirm Resetting Mod Colors</source>
        <translation>確認重設 Mod 顏色</translation>
    </message>
    <message>
        <source>Are you sure you want to reset all mod colors?</source>
        <translation>您確定要重設所有模組顏色嗎？</translation>
    </message>
</context>
<context>
    <name>PlayerLogTab</name>
    <message>
        <source>File Info</source>
        <translation>文件資訊</translation>
    </message>
    <message>
        <source>Path:</source>
        <translation>路徑：</translation>
    </message>
    <message>
        <source>Size:</source>
        <translation>大小：</translation>
    </message>
    <message>
        <source>Modified:</source>
        <translation>修改時間：</translation>
    </message>
    <message>
        <source>Statistics</source>
        <translation>統計資訊</translation>
    </message>
    <message>
        <source>Loading file... %p%</source>
        <translation>正在加載檔案...%p%</translation>
    </message>
    <message>
        <source>Total Lines: {total_lines}</source>
        <translation>總行數: {total_lines}</translation>
    </message>
    <message>
        <source>Infos: {infos}</source>
        <translation>資訊: {infos}</translation>
    </message>
    <message>
        <source>Keybinds: {keybinds}</source>
        <translation>按鍵綁定: {keybinds}</translation>
    </message>
    <message>
        <source>Mod Issues: {mod_issues}</source>
        <translation>模組問題: {mod_issues}</translation>
    </message>
    <message>
        <source>Warnings: {warnings}</source>
        <translation>警告: {warnings}</translation>
    </message>
    <message>
        <source>Errors: {errors}</source>
        <translation>錯誤: {errors}</translation>
    </message>
    <message>
        <source>Exceptions: {exceptions}</source>
        <translation>異常: {exceptions}</translation>
    </message>
    <message>
        <source>All Issues: {all_issues}</source>
        <translation>所有問題: {all_issues}</translation>
    </message>
    <message>
        <source>Auto Load Game Log on Startup</source>
        <translation>啟動時自動加載遊戲日誌</translation>
    </message>
    <message>
        <source>If checked, the Game log will be loaded automatically on startup.</source>
        <translation>如果選中，遊戲日誌將在啟動時自動加載。</translation>
    </message>
    <message>
        <source>Enable Real-Time Log Monitoring</source>
        <translation>啟用實時日誌監控</translation>
    </message>
    <message>
        <source>Enable real-time monitoring of Player.log file changes.</source>
        <translation>啟用對 Player.log 文件更改的實時監控。</translation>
    </message>
    <message>
        <source>Refresh</source>
        <translation>重新整理</translation>
    </message>
    <message>
        <source>Export</source>
        <translation>導出</translation>
    </message>
    <message>
        <source>Clear Log Display</source>
        <translation>清除日誌顯示</translation>
    </message>
    <message>
        <source>Load Game Log</source>
        <translation>加載遊戲日誌</translation>
    </message>
    <message>
        <source>Loads the game&apos;s Player.log file.</source>
        <translation>加載遊戲的 Player.log 文件。</translation>
    </message>
    <message>
        <source>Load Log from File</source>
        <translation>從文件加載日誌</translation>
    </message>
    <message>
        <source>Open a file dialog to select a log file</source>
        <translation>開啟文件對話框以選擇日誌文件</translation>
    </message>
    <message>
        <source>Load Log from Link</source>
        <translation>從鏈接加載日誌</translation>
    </message>
    <message>
        <source>Load log content from a URL</source>
        <translation>從 URL 加載日誌內容</translation>
    </message>
    <message>
        <source>Search and Filter</source>
        <translation>搜索和篩選</translation>
    </message>
    <message>
        <source>Search log entries...</source>
        <translation>搜索日誌條目...</translation>
    </message>
    <message>
        <source>All Entries</source>
        <translation>所有條目</translation>
    </message>
    <message>
        <source>Infos Only</source>
        <translation>僅資訊</translation>
    </message>
    <message>
        <source>Keybinds Only</source>
        <translation>僅按鍵綁定</translation>
    </message>
    <message>
        <source>Mod Issues</source>
        <translation>模組問題</translation>
    </message>
    <message>
        <source>Warnings Only</source>
        <translation>僅警告</translation>
    </message>
    <message>
        <source>Errors Only</source>
        <translation>僅錯誤</translation>
    </message>
    <message>
        <source>Exceptions Only</source>
        <translation>僅異常</translation>
    </message>
    <message>
        <source>All Issues</source>
        <translation>所有問題</translation>
    </message>
    <message>
        <source>Filter by mod name...</source>
        <translation>按模組名稱篩選...</translation>
    </message>
    <message>
        <source>Highlight Color</source>
        <translation>高亮顏色</translation>
    </message>
    <message>
        <source>Pick color for search and navigation highlighting</source>
        <translation>選擇搜索和導航高亮的顏色</translation>
    </message>
    <message>
        <source>Previous</source>
        <translation>上一個</translation>
    </message>
    <message>
        <source>Next</source>
        <translation>下一個</translation>
    </message>
    <message>
        <source>Quick Navigation</source>
        <translation>快速導航</translation>
    </message>
    <message>
        <source>Scroll to End</source>
        <translation>滾動到末尾</translation>
    </message>
    <message>
        <source>Scroll to the end of the log display</source>
        <translation>滾動到日誌顯示的末尾</translation>
    </message>
    <message>
        <source>Reading file... %p%</source>
        <translation>正在讀取檔案...%p%</translation>
    </message>
    <message>
        <source>Path: Loaded from URL: {url}</source>
        <translation>路徑: 從 URL 加載: {url}</translation>
    </message>
    <message>
        <source>Path: Loaded from URL</source>
        <translation>路徑: 從 URL 加載</translation>
    </message>
    <message>
        <source>Size: {size:,} bytes</source>
        <translation>大小: {size:,} 字節</translation>
    </message>
    <message>
        <source>Modified: N/A</source>
        <translation>修改時間: 不適用</translation>
    </message>
    <message>
        <source>Path: N/A</source>
        <translation>路徑: 不適用</translation>
    </message>
    <message>
        <source>Size: N/A</source>
        <translation>大小: 不適用</translation>
    </message>
    <message>
        <source>Player log file not found.</source>
        <translation>未找到玩家日誌文件。</translation>
    </message>
    <message>
        <source>Reading log from URL... %p%</source>
        <translation>從 URL 讀取日誌...%p%</translation>
    </message>
    <message>
        <source>Enter URL:</source>
        <translation>輸入 URL：</translation>
    </message>
    <message>
        <source>Log loaded successfully from URL</source>
        <translation>日誌已成功從 URL 加載</translation>
    </message>
    <message>
        <source>Failed to load log from URL</source>
        <translation>從 URL 加載日誌失敗</translation>
    </message>
    <message>
        <source>Failed due to error: {error}</source>
        <translation>失敗，錯誤資訊: {error}</translation>
    </message>
    <message>
        <source>Path: {path_str}</source>
        <translation>路徑: {path_str}</translation>
    </message>
    <message>
        <source>Size: {size_str}</source>
        <translation>大小: {size_str}</translation>
    </message>
    <message>
        <source>Modified: {modified_str}</source>
        <translation>修改時間: {modified_str}</translation>
    </message>
    <message>
        <source>Info</source>
        <translation>資訊</translation>
    </message>
    <message>
        <source>Keybind</source>
        <translation>按鍵綁定</translation>
    </message>
    <message>
        <source>Mod_issue</source>
        <translation>模組問題</translation>
    </message>
    <message>
        <source>Warning</source>
        <translation>警告</translation>
    </message>
    <message>
        <source>Error</source>
        <translation>錯誤</translation>
    </message>
    <message>
        <source>Exception</source>
        <translation>異常</translation>
    </message>
    <message>
        <source>Jump to previous {lower} entry</source>
        <translation>跳轉到上一個 {lower} 條目</translation>
    </message>
    <message>
        <source>Jump to next {lower} entry</source>
        <translation>跳轉到下一個 {lower} 條目</translation>
    </message>
    <message>
        <source>Total Lines: 0</source>
        <translation>總行數: 0</translation>
    </message>
    <message>
        <source>Infos: 0</source>
        <translation>資訊: 0</translation>
    </message>
    <message>
        <source>Keybinds: 0</source>
        <translation>按鍵綁定: 0</translation>
    </message>
    <message>
        <source>Mod Issues: 0</source>
        <translation>模組問題: 0</translation>
    </message>
    <message>
        <source>Warnings: 0</source>
        <translation>警告: 0</translation>
    </message>
    <message>
        <source>Errors: 0</source>
        <translation>錯誤: 0</translation>
    </message>
    <message>
        <source>Exceptions: 0</source>
        <translation>異常: 0</translation>
    </message>
    <message>
        <source>All Issues: 0</source>
        <translation>所有問題: 0</translation>
    </message>
    <message>
        <source>Controls</source>
        <translation>控制</translation>
    </message>
    <message>
        <source>Pick Highlight Color</source>
        <translation>選擇高亮顏色</translation>
    </message>
</context>
<context>
    <name>Rentry Auth Code Not Found </name>
    <message>
        <source>RimSort can work without rentry auth code. But To enable full functionality of renry.co you need to email support@rentry.co and request an auth code. Then paste it into Settings -&gt; Advanced -&gt; Rentry Auth.</source>
        <translation>RimSort 可以在沒有 rentry 授權碼的情況下工作。但要啟用 rentry.co 的全部功能，你需要發送郵件到 support@rentry.co 並請求一個授權碼。然後將其粘貼到 設置 -&gt; 高級 -&gt; Rentry 授權。</translation>
    </message>
</context>
<context>
    <name>RentryError</name>
    <message>
        <source>Failed to fetch Rentry Content</source>
        <translation>無法獲取 Rentry 內容</translation>
    </message>
    <message>
        <source>Rentry returned status code: {code}</source>
        <translation>Rentry 返回狀態碼: {code}</translation>
    </message>
    <message>
        <source>RimSort failed to fetch the content from the provided Rentry link. This may be due to an invalid link, your internet connection, or Rentry.co being down. It may also be the result of a captcha. Please try again later.</source>
        <translation>RimSort 無法從提供的 Rentry 鏈接獲取內容。這可能是由於無效的鏈接、你的互聯網連接或 Rentry.co 宕機。也可能是驗證碼的結果。請稍後再試。</translation>
    </message>
    <message>
        <source>Network Error</source>
        <translation>網絡錯誤</translation>
    </message>
    <message>
        <source>Network error occurred while processing Rentry, Please check your internet connection.</source>
        <translation>在處理 Rentry 時發生網絡錯誤，請檢查你的互聯網連接。</translation>
    </message>
    <message>
        <source>Rentry Auth Code Not Found</source>
        <translation>Rentry 授權碼未找到</translation>
    </message>
</context>
<context>
    <name>RentryImport</name>
    <message>
        <source>Enter Rentry.co link</source>
        <translation>輸入 Rentry.co 鏈接</translation>
    </message>
    <message>
        <source>Enter the Rentry.co link:</source>
        <translation>輸入 Rentry.co 鏈接：</translation>
    </message>
    <message>
        <source>Invalid Rentry Link</source>
        <translation>無效的 Rentry 鏈接</translation>
    </message>
    <message>
        <source>Invalid Rentry link, Please enter a valid Rentry link.</source>
        <translation>無效的 Rentry 鏈接，請輸入一個有效的 Rentry 鏈接。</translation>
    </message>
    <message>
        <source>Error</source>
        <translation>錯誤</translation>
    </message>
    <message>
        <source>An error occurred: {e}</source>
        <translation>發生錯誤: {e}</translation>
    </message>
</context>
<context>
    <name>RentryUpload</name>
    <message>
        <source>Error</source>
        <translation>錯誤</translation>
    </message>
    <message>
        <source>An error occurred: {e}</source>
        <translation>發生錯誤: {e}</translation>
    </message>
</context>
<context>
    <name>RimSort</name>
    <message>
        <source>RimSort Already Running</source>
        <translation>RimSort 已運行</translation>
    </message>
    <message>
        <source>Another instance of RimSort is already running.</source>
        <translation>RimSort 的另一個實例已在執行中。</translation>
    </message>
    <message>
        <source>Please close the existing instance before starting a new one.</source>
        <translation>請先關閉現有實例，然後再啟動新實例。</translation>
    </message>
</context>
<context>
    <name>RuleEditor</name>
    <message>
        <source>No mod currently being edited</source>
        <translation>目前沒有正在編輯的模組</translation>
    </message>
    <message>
        <source>About.xml (loadAfter)</source>
        <translation>About.xml (loadAfter)</translation>
    </message>
    <message>
        <source>About.xml (loadBefore)</source>
        <translation>About.xml (loadBefore)</translation>
    </message>
    <message>
        <source>Community Rules (loadAfter)</source>
        <translation>社區規則 (loadAfter)</translation>
    </message>
    <message>
        <source>Community Rules (loadBefore)</source>
        <translation>社區規則 (loadBefore)</translation>
    </message>
    <message>
        <source>Force load at bottom of list</source>
        <translation>在列表底部加載</translation>
    </message>
    <message>
        <source>User Rules (loadAfter)</source>
        <translation>用戶規則 (loadAfter)</translation>
    </message>
    <message>
        <source>User Rules (loadBefore)</source>
        <translation>用戶規則 (loadBefore)</translation>
    </message>
    <message>
        <source>Name</source>
        <translation>名稱</translation>
    </message>
    <message>
        <source>PackageId</source>
        <translation>包名</translation>
    </message>
    <message>
        <source>Rule source</source>
        <translation>規則來源</translation>
    </message>
    <message>
        <source>Rule type</source>
        <translation>規則類型</translation>
    </message>
    <message>
        <source>Comment</source>
        <translation>備註</translation>
    </message>
    <message>
        <source>Save rules to communityRules.json</source>
        <translation>保存規則到 communityRules.json</translation>
    </message>
    <message>
        <source>Save rules to userRules.json</source>
        <translation>保存規則到 userRules.json</translation>
    </message>
    <message>
        <source>Search mods by name</source>
        <translation>按名稱搜索模組</translation>
    </message>
    <message>
        <source>RimSort - Rule Editor</source>
        <translation>RimSort - 規則編輯器</translation>
    </message>
    <message>
        <source>Duplicate rule</source>
        <translation>重複規則</translation>
    </message>
    <message>
        <source>Tried to add duplicate rule.</source>
        <translation>嘗試添加重複的規則</translation>
    </message>
    <message>
        <source>Skipping creation of duplicate rule!</source>
        <translation>正在略過重複規則的建立！！</translation>
    </message>
    <message>
        <source>Enter comment</source>
        <translation>輸入備註</translation>
    </message>
    <message>
        <source>Enter a comment to annotate why this rule exists.
                      This is useful for your own records, as well as others.</source>
        <translation>輸入備註，提供你添加此規則的原因：
                      這對你自己的記錄以及其他人都有用。</translation>
    </message>
    <message>
        <source>Rules from mods&apos;s About.xml cannot be modified. Only &apos;Community Rules&apos; and &apos;User Rules&apos; are allowed.</source>
        <translation>從模組 About.xml 的規則不能被修改。只有 &apos;Community Rules&apos; 和 &apos;User Rules&apos; 是被允許的。</translation>
    </message>
    <message>
        <source>Rules can be Modified.</source>
        <translation>規則可以被修改。</translation>
    </message>
    <message>
        <source>Editing rules for: {name}</source>
        <translation>正在編輯規則：{name}</translation>
    </message>
    <message>
        <source>Show About.xml rules</source>
        <translation>顯示 About.xml 規則</translation>
    </message>
    <message>
        <source>Edit Community Rules</source>
        <translation>編輯社區規則</translation>
    </message>
    <message>
        <source>Edit User Rules</source>
        <translation>編輯用戶規則</translation>
    </message>
    <message>
        <source>Hide About.xml rules</source>
        <translation>隱藏 About.xml 規則</translation>
    </message>
    <message>
        <source>Lock Community Rules</source>
        <translation>隱藏社區規則</translation>
    </message>
    <message>
        <source>Lock User Rules</source>
        <translation>隱藏用戶規則</translation>
    </message>
    <message>
        <source>Enter a comment to annotate why this rule exists.This is useful for your own records, as well as others.</source>
        <translation>輸入備註，提供你添加此規則的原因：這對你自己的記錄以及其他人都有用。</translation>
    </message>
    <message>
        <source>Enter a comment to annotate why this rule exists. This is useful for your own records, as well as others.</source>
        <translation>輸入備註，提供你添加此規則的原因：這對你自己的記錄以及其他人都有用。</translation>
    </message>
    <message>
        <source>Open this mod in the editor</source>
        <translation>在規則編輯器中開啟模組</translation>
    </message>
    <message>
        <source>Remove this rule</source>
        <translation>刪除此規則</translation>
    </message>
    <message>
        <source>About.xml (incompatibilitiesWith)</source>
        <translation>About.xml (incompatibilitiesWith)</translation>
    </message>
    <message>
        <source>Community Rules (incompatibilitiesWith)</source>
        <translation>社區規則 (incompatibilitiesWith)</translation>
    </message>
    <message>
        <source>User Rules (incompatibilitiesWith)</source>
        <translation>用戶規則 (incompatibilitiesWith)</translation>
    </message>
    <message>
        <source>Force load at top of list</source>
        <translation>在列表頂部加載</translation>
    </message>
</context>
<context>
    <name>RunnerPanel</name>
    <message>
        <source>Clear the text currently displayed by the runner</source>
        <translation>清除運行程序中目前顯示的文本</translation>
    </message>
    <message>
        <source>Re-run the process last used by the runner</source>
        <translation>重新運行上次由運行器使用的進程</translation>
    </message>
    <message>
        <source>Kill a process currently being executed by the runner</source>
        <translation>關閉目前由運行器執行的進程</translation>
    </message>
    <message>
        <source>SteamCMD downloader</source>
        <translation>SteamCMD 下載器</translation>
    </message>
    <message>
        <source>Process Complete</source>
        <translation>處理完成</translation>
    </message>
    <message>
        <source>Process complete, you can close the window.</source>
        <translation>處理完成，你可以關閉窗口。</translation>
    </message>
    <message>
        <source>Close Window</source>
        <translation>關閉窗口</translation>
    </message>
    <message>
        <source>Ok</source>
        <translation>確定</translation>
    </message>
    <message>
        <source>Save the current output to a file</source>
        <translation>將目前輸出保存到文件</translation>
    </message>
    <message>
        <source>Save Runner Output</source>
        <translation>保存運行器輸出</translation>
    </message>
    <message>
        <source>Text files (*.txt)</source>
        <translation>文本文件 (*.txt)</translation>
    </message>
    <message>
        <source>SteamCMD Downloader Login error</source>
        <translation>Steamcmd下載器登錄錯誤</translation>
    </message>
    <message>
        <source>SteamCMD reported a login error. Please ensure you are connected to internet and steamcmd is not blocked by your firewall.</source>
        <translation>SteamCMD報告了登錄誤差。請確保您連接到Internet，並且防火牆不會阻止SteamCMD。</translation>
    </message>
    <message>
        <source>SteamCMD failed to download mod(s)! Would you like to retry download of the mods that failed?&lt;br&gt;&lt;br&gt;Click &apos;Show Details&apos; to see a list of mods that failed.</source>
        <translation>SteamCMD 無法下載模組！您想重試下載失敗的模組嗎？ &lt;br&gt;&lt;br&gt;按一下「顯示詳細資料」以查看失敗的模組清單。</translation>
    </message>
</context>
<context>
    <name>SearchGuide</name>
    <message>
        <source>The mod&apos;s name</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The mod&apos;s package id</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The tags you gave the mod</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The mod&apos;s authors</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The mod&apos;s Workshop id</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The mod&apos;s own version</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The game versions the mod supports</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The notes you wrote for the mod</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Search guide</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>A word finds a mod whose name holds it, and every term has to hold. A word with a prefix searches that field instead. Quotes keep a phrase together, and a term forgives a typo or letters skipped in order.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Examples:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>How to search</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>SearchWorker</name>
    <message>
        <source>Searching in: {root_path}</source>
        <translation>正在搜索：{root_path}</translation>
    </message>
    <message>
        <source>Search complete</source>
        <translation>搜索完成</translation>
    </message>
</context>
<context>
    <name>Settings</name>
    <message>
        <source>Settings Load Error</source>
        <translation>設定載入錯誤</translation>
    </message>
    <message>
        <source>If you proceed, a backup of the corrupted file will be saved to {corrupted_path}.</source>
        <translation>如果繼續，損壞檔案的備份將會儲存到 {corrupted_path}。</translation>
    </message>
    <message>
        <source>Proceed</source>
        <translation>繼續</translation>
    </message>
    <message>
        <source>Exit RimSort</source>
        <translation>退出邊緣排序</translation>
    </message>
    <message>
        <source>Settings Recovery Failed</source>
        <translation>Settings Recovery Failed</translation>
    </message>
    <message>
        <source>RimSort failed to recover your settings from the backup. You may be able to manually recover your settings by restoring &quot;settings.json.backup&quot; or &quot;settings.json.backup.old&quot; from {backups_folder} to {settings_file}.</source>
        <translation>RimSort 无法从备份恢复您的设置。您可以透過將「settings.json.backup」或「settings.json.backup.old」從 {backups_folder} 還原到 {settings_file} 來手動恢復您的設定。</translation>
    </message>
    <message>
        <source>Your settings file seems to be corrupted and cannot be loaded.</source>
        <translation>您的設定檔似乎已損壞且無法載入。</translation>
    </message>
    <message>
        <source>RimSort found a backup at {backup_path}. Do you want to attempt to recover your settings from this backup?</source>
        <translation>RimSort 在 {backup_path} 找到備份。您想嘗試從此備份還原您的設定嗎？</translation>
    </message>
    <message>
        <source>RimSort found an old backup at {backup_path}. Do you want to attempt to recover your settings from this backup?</source>
        <translation>RimSort 在 {backup_path} 找到舊備份。您想嘗試從此備份還原您的設定嗎？</translation>
    </message>
    <message>
        <source>No backup file was found, RimSort will reset your settings to defaults.</source>
        <translation>未找到備份文件，RimSort 會將您的設定重設為預設值。</translation>
    </message>
</context>
<context>
    <name>SettingsController</name>
    <message>
        <source>Steam Integration</source>
        <translation>蒸汽集成</translation>
    </message>
    <message>
        <source>Reset to defaults</source>
        <translation>恢復預設設置</translation>
    </message>
    <message>
        <source>Are you sure you want to reset all settings to their default values?</source>
        <translation>你確定要將所有設置恢復為預設值嗎？</translation>
    </message>
    <message>
        <source>The selected game folder does not contain a valid RimWorld executable.&lt;br&gt;&lt;br&gt;Please select a valid game location.&lt;br&gt;&lt;br&gt;Windows: RimWorld.exe, RimWorldWin64.exe or RimWorldWin.exe&lt;br&gt;&lt;br&gt;Mac: RimWorld.app or RimWorldMac.app&lt;br&gt;&lt;br&gt;Linux: RimWorld, RimWorldLinux64 or RimWorldLinux&lt;br&gt;&lt;br&gt;RimWorld.exe, RimWorldWin64.exe or RimWorldWin.exe for Windows builds on Linux</source>
        <translation>所選遊戲資料夾不包含有效的 RimWorld 可執行檔。 &lt;br&gt;&lt;br&gt;請選擇有效的遊戲位置。 &lt;br&gt;&lt;br&gt;Windows：RimWorld.exe、RimWorldWin64.exe 或 RimWorldWin.exe&lt;br&gt;&lt;br&gt;Mac：RimWorld.app 或 RimWorldMac.app&lt;br&gt;&lt;br&gt;Linux：RimWorld、RimWorldLinux？ &lt;br&gt; &lt;br&gt;</translation>
    </message>
    <message>
        <source>The selected local mods folder location is not a valid directory.&lt;br&gt;&lt;br&gt;Please select a valid folder for local mods.&lt;br&gt;&lt;br&gt;The local mods folder should be the &apos;Mods&apos; subfolder within the game content directory.</source>
        <translation>The selected local mods folder location is not a valid directory.&lt;br&gt;&lt;br&gt;Please select a valid folder for local mods.&lt;br&gt;&lt;br&gt;The local mods folder should be the &apos;Mods&apos; subfolder within the game content directory.</translation>
    </message>
    <message>
        <source>Game content not found</source>
        <translation>找不到遊戲內容</translation>
    </message>
    <message>
        <source>The game executable is valid, but RimSort could not locate its content.</source>
        <translation>遊戲可執行檔有效，但 RimSort 無法找到其內容。</translation>
    </message>
    <message>
        <source>Version and mod discovery are incomplete. Check the game content paths.</source>
        <translation>版本和模組發現不完整。檢查遊戲內容路徑。</translation>
    </message>
    <message>
        <source>The selected config folder is not a directory.&lt;br&gt;&lt;br&gt;Please select an existing config folder.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Invalid Game Location</source>
        <translation>遊戲地點無效</translation>
    </message>
    <message>
        <source>Could not save the Save button blinking preference.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Invalid Local Mods Folder</source>
        <translation>無效的本地 Mod 資料夾</translation>
    </message>
    <message>
        <source>Invalid Config Folder</source>
        <translation>無效的配置資料夾</translation>
    </message>
</context>
<context>
    <name>SettingsDialog</name>
    <message>
        <source>Settings</source>
        <translation>設置</translation>
    </message>
    <message>
        <source>Reset to Defaults</source>
        <translation>恢復預設設置</translation>
    </message>
    <message>
        <source>Cancel</source>
        <translation>取消</translation>
    </message>
    <message>
        <source>OK</source>
        <translation>確認</translation>
    </message>
    <message>
        <source>Locations</source>
        <translation>路徑</translation>
    </message>
    <message>
        <source>Clear All Locations</source>
        <translation>清空所有路徑</translation>
    </message>
    <message>
        <source>Autodetect</source>
        <translation>自動檢測</translation>
    </message>
    <message>
        <source>Open…</source>
        <translation>開啟</translation>
    </message>
    <message>
        <source>Choose…</source>
        <translation>選擇</translation>
    </message>
    <message>
        <source>Clear…</source>
        <translation>清空</translation>
    </message>
    <message>
        <source>Use Default</source>
        <translation>使用默認值</translation>
    </message>
    <message>
        <source>Leave empty to use default location</source>
        <translation>留空以使用默認位置</translation>
    </message>
    <message>
        <source>Game Launch</source>
        <translation>遊戲發布</translation>
    </message>
    <message>
        <source>Databases</source>
        <translation>資料庫</translation>
    </message>
    <message>
        <source>Automatically backup saves on first daily launch</source>
        <translation>首次每日啟動時自動備份存檔</translation>
    </message>
    <message>
        <source>If enabled, RimSort will automatically backup saves on the first daily launch.</source>
        <translation>如果啟用，RimSort將在每日首次啟動時自動備份存檔。</translation>
    </message>
    <message>
        <source>Number of backups to keep:</source>
        <translation>保留備份數量：</translation>
    </message>
    <message>
        <source>The number of backups to keep. Set to -1 to keep all backups, 0 to delete all.</source>
        <translation>保留的備份數量。設置為-1保留所有備份，設置為0刪除所有備份。</translation>
    </message>
    <message>
        <source>Number of saves to compress:</source>
        <translation>要壓縮的存檔數量：</translation>
    </message>
    <message>
        <source>The number of recent saves to include in the backup. Set to -1 to compress all saves, 0 to compress none.</source>
        <translation>備份中包含的近期存檔數量。設置為-1則壓縮所有存檔，設置為0則不壓縮任何存檔。</translation>
    </message>
    <message>
        <source>None</source>
        <translation>無</translation>
    </message>
    <message>
        <source>Protanopia</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Protanomaly</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Deuteranopia</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Deuteranomaly</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Tritanopia</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Tritanomaly</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No {none_lbl} will be used.</source>
        <translation>不使用 {none_lbl}</translation>
    </message>
    <message>
        <source>GitHub</source>
        <translation>GitHub</translation>
    </message>
    <message>
        <source>Upload…</source>
        <translation>上傳</translation>
    </message>
    <message>
        <source>Download…</source>
        <translation>下載</translation>
    </message>
    <message>
        <source>URL</source>
        <translation>網址</translation>
    </message>
    <message>
        <source>https://github.com/.../archive/refs/heads/main.zip</source>
        <translation>https://github.com/.../archive/refs/heads/main.zip</translation>
    </message>
    <message>
        <source>Local File</source>
        <translation>本地文件</translation>
    </message>
    <message>
        <source>Community Rules database</source>
        <translation>社區規則資料庫</translation>
    </message>
    <message>
        <source>community rules database</source>
        <translation>社區規則資料庫</translation>
    </message>
    <message>
        <source>Steam Workshop database</source>
        <translation>Steam 工作坊資料庫</translation>
    </message>
    <message>
        <source>&quot;No Version Warning&quot; Database</source>
        <translation>&apos;&apos;無版本警告&apos;&apos; 資料庫</translation>
    </message>
    <message>
        <source>&quot;Use This Instead&quot; Database</source>
        <translation>『改用此項』資料庫</translation>
    </message>
    <message>
        <source>Sorting</source>
        <translation>排序</translation>
    </message>
    <message>
        <source>Alphabetically</source>
        <translation>按字母排序</translation>
    </message>
    <message>
        <source>Topologically</source>
        <translation>按拓撲排序</translation>
    </message>
    <message>
        <source>Game location</source>
        <translation>比賽地點</translation>
    </message>
    <message>
        <source>Config location</source>
        <translation>配置位置</translation>
    </message>
    <message>
        <source>Steam mods location</source>
        <translation>Steam 模組位置</translation>
    </message>
    <message>
        <source>Local mods location</source>
        <translation>本地模組位置</translation>
    </message>
    <message>
        <source>Instance folder location (optional)</source>
        <translation>實例資料夾位置（可選）</translation>
    </message>
    <message>
        <source>Backup Settings</source>
        <translation>備份設定</translation>
    </message>
    <message>
        <source>Integration with recent save</source>
        <translation>與最近保存的集成</translation>
    </message>
    <message>
        <source>Mod list history</source>
        <translation>模組列表歷史記錄</translation>
    </message>
    <message>
        <source>Save a snapshot of the mod list every time it is saved</source>
        <translation>每次儲存時都會儲存 mod 清單的快照</translation>
    </message>
    <message>
        <source>If enabled, RimSort writes a timestamped copy of the active and inactive mod lists on every save so you can compare them later (File → Mod List History…).</source>
        <translation>如果啟用，RimSort 會在每次儲存時寫入活動和非活動 Mod 清單的帶有時間戳記的副本，以便您稍後可以比較它們（檔案 → Mod 清單歷史記錄...）。</translation>
    </message>
    <message>
        <source>Number of snapshots to keep:</source>
        <translation>要保留的快照數量：</translation>
    </message>
    <message>
        <source>The number of mod list snapshots to keep. Set to -1 to keep all.</source>
        <translation>要保留的 mod 清單快照的數量。設定為 -1 以保留全部。</translation>
    </message>
    <message>
        <source>RimWorld Versions Database</source>
        <translation>RimWorld 版本資料庫</translation>
    </message>
    <message>
        <source>Auxiliary Metadata DB deletion time limit in seconds. (Delete instantly 0, Never Delete -1)</source>
        <translation>輔助元資料資料庫刪除時間限制（以秒為單位）。 （立即刪除0，永不刪除-1）</translation>
    </message>
    <message>
        <source>To enable editing of this time limit, enable the checkbox (Enable editing) on the right.
After a mod is deleted, this is the time we wait until this mod item is deleted from the Auxiliary Metadata DB.
This Auxiliary DB contains info for mod colors, toggled warning, user notes etc.
This basically preserves your mod coloring, user notes etc. for this many seconds after deletion.
(This applies to deletion outside of RimSort too)</source>
        <translation>若要啟用對此時間限制的編輯，請啟用右側的核取方塊（啟用編輯）。
刪除 mod 後，這是我們等待該 mod 項目從輔助元資料 DB 中刪除的時間。
此輔助資料庫包含模組顏色、切換警告、使用者註釋等資訊。
這基本上會在刪除後的幾秒鐘內保留您的模組顏色、使用者註釋等。
（這也適用於 RimSort 以外的刪除）</translation>
    </message>
    <message>
        <source>Sorting Method</source>
        <translation>排序方式</translation>
    </message>
    <message>
        <source>Dependencies Handling Behavior</source>
        <translation>依賴關係處理行為</translation>
    </message>
    <message>
        <source>Use dependency rules for sorting.</source>
        <translation>使用依賴規則進行排序</translation>
    </message>
    <message>
        <source>If enabled, also uses moddependencies as loadTheseBefore, and mods will be sorted such that dependencies are loaded before the dependent mod.</source>
        <translation>如果啟用，也會使用moddependencies作為loadTheseBefore，模組會按依賴關係排序，確保依賴項在依賴的模組之前加載。</translation>
    </message>
    <message>
        <source>Prompt user to download dependencies when click in Sort</source>
        <translation>在點擊排序時提示用戶下載依賴項</translation>
    </message>
    <message>
        <source>XML Parsing Behavior</source>
        <translation>XML 解析行為</translation>
    </message>
    <message>
        <source>When enabled, *ByVersion tags take precedence over the base tags, 
If a matching version tag exists but is empty, the base tag is ignored. 
e.g.(modDependenciesByVersion, loadAfterByVersion, loadBeforeByVersion, incompatibleWithByVersion, descriptionsByVersion)</source>
        <translation>啟用後，*ByVersion標籤優先於基礎標籤，
如果存在匹配的版本標籤但為空，則忽略基礎標籤。
例如：(modDependenciesByVersion, loadAfterByVersion, loadBeforeByVersion, incompatibleWithByVersion, descriptionsByVersion)</translation>
    </message>
    <message>
        <source>Case-insensitive About.xml lookup</source>
        <translation>不區分大小寫的 About.xml 查找</translation>
    </message>
    <message>
        <source>Enable case-insensitive lookup for About/About.xml.
Some mods use incorrect casing (e.g., about/about.xml) which breaks on
case-sensitive filesystems (Linux). Per the RimWorld modding spec, the
correct path is About/About.xml.
See: https://www.rimworldwiki.com/wiki/Modding_Tutorials/About.xml</source>
        <translation>對 About/About.xml 啟用不區分大小寫的查找。
某些 mod 使用不正確的大小寫（例如 about/about.xml），這會導致
區分大小寫的檔案系統 (Linux)。根據 RimWorld 改裝規範，
正確的路徑是 About/About.xml。
請參閱：https://www.rimworldwiki.com/wiki/Modding_Tutorials/About.xml</translation>
    </message>
    <message>
        <source>Mod list options</source>
        <translation>模組清單選項</translation>
    </message>
    <message>
        <source>Notifies to download mods that may be missing in the active modlist</source>
        <translation>通知下載活動模組列表中可能缺失的模組</translation>
    </message>
    <message>
        <source>Notifies and displays the mods that have the same packageid</source>
        <translation>通知並顯示具有相同包ID的模組</translation>
    </message>
    <message>
        <source>Show recently updated mods indicator</source>
        <translation>顯示最近更新的模組指示器</translation>
    </message>
    <message>
        <source>Shows an icon on Steam Workshop mods that were updated within the configured number of days. The update time is refreshed when RimSort refreshes its metadata.</source>
        <translation>在配置的天數內更新的 Steam 創意工坊模組上顯示圖示。當 RimSort 刷新其元資料時，更新時間也會刷新。</translation>
    </message>
    <message>
        <source>Days to consider a mod recently updated:</source>
        <translation>考慮最近更新的模組的天數：</translation>
    </message>
    <message>
        <source>Show startup load time per mod</source>
        <translation>顯示每個模組的啟動載入時間</translation>
    </message>
    <message>
        <source>Shows each mod&apos;s game startup time, measured by the &apos;Loading Progress&apos; mod. Requires that mod with its &apos;Track startup loading impact&apos; setting enabled, and a saved startup impact report (StartupImpactData.xml in the RimWorld save data folder).</source>
        <translation>顯示每個模組的遊戲啟動時間，由「載入進度」模組測量。需要該 mod 啟用「追蹤啟動載入影響」設置，並儲存啟動影響報告（RimWorld 保存資料資料夾中的 StartupImpactData.xml）。</translation>
    </message>
    <message>
        <source>Hides invalid mods, not recommended to enable</source>
        <translation>隱藏無效模組，不建議啟用</translation>
    </message>
    <message>
        <source>Inactive Mods Sorting</source>
        <translation>不活躍 Mod 排序</translation>
    </message>
    <message>
        <source>Save inactive mods sort state</source>
        <translation>保存未啟用模組排序狀態</translation>
    </message>
    <message>
        <source>DB Builder</source>
        <translation>資料庫構建器</translation>
    </message>
    <message>
        <source>When building the database:</source>
        <translation>建立資料庫時：</translation>
    </message>
    <message>
        <source>Get PublishedFileIDs from locally installed mods.</source>
        <translation>從本地安裝的模組獲取 PublishedFileIDs</translation>
    </message>
    <message>
        <source>Mods you wish to update must be installed, as the initial DB is built including data from mods&apos; About.xml files.</source>
        <translation>你希望更新的模組必須已安裝，因為初始資料庫是根據模組的 About.xml 文件中的數據構建的。</translation>
    </message>
    <message>
        <source>Get PublishedFileIDs from the Steam Workshop.</source>
        <translation>從 Steam 工作坊獲取 PublishedFileIDs</translation>
    </message>
    <message>
        <source>Mods to be updated don&apos;t have to be installed, as the initial DB is built by scraping the Steam Workshop.</source>
        <translation>需要更新的模組不必已安裝，因為初始資料庫是通過抓取 Steam 工作坊構建的。</translation>
    </message>
    <message>
        <source>Query DLC dependency data with Steamworks API</source>
        <translation>通過 Steamworks API 查詢 DLC 依賴數據</translation>
    </message>
    <message>
        <source>Update database instead of overwriting</source>
        <translation>更新資料庫而不是覆蓋</translation>
    </message>
    <message>
        <source>Steam API key:</source>
        <translation>Steam API key:</translation>
    </message>
    <message>
        <source>Download all published Workshop mods via:</source>
        <translation>通過以下方式下載所有已發佈的工作坊模組：</translation>
    </message>
    <message>
        <source>SteamCMD</source>
        <translation>SteamCMD</translation>
    </message>
    <message>
        <source>Steam</source>
        <translation>Steam</translation>
    </message>
    <message>
        <source>Compare Databases</source>
        <translation>比較資料庫</translation>
    </message>
    <message>
        <source>Merge Databases</source>
        <translation>合併資料庫</translation>
    </message>
    <message>
        <source>Build Database</source>
        <translation>構建資料庫</translation>
    </message>
    <message>
        <source>Database expiry in seconds for example, 604800 for 7 days. and 0 for no expiry.</source>
        <translation>資料庫過期時間（以秒為單位），例如 604800 表示 7 天。 0 表示沒有過期時間。</translation>
    </message>
    <message>
        <source>Internal Tools</source>
        <translation>內部工具</translation>
    </message>
    <message>
        <source>Validate downloaded mods</source>
        <translation>驗證已經下載的模組</translation>
    </message>
    <message>
        <source>Automatically clear depot cache</source>
        <translation>自動清除倉庫緩存</translation>
    </message>
    <message>
        <source>Automatically clear the depot cache before downloading mods through SteamCMD.
This may potentially prevent some issues with downloading mods such as download failures and deleted mods repopulating.</source>
        <translation>在使用 SteamCMD 下載模組前自動清除倉庫緩存。
這可能避免在下載模組時出現的一些問題，例如下載失敗以及已刪除模組重新生成的情況。</translation>
    </message>
    <message>
        <source>SteamCMD installation location</source>
        <translation>SteamCMD安裝位置</translation>
    </message>
    <message>
        <source>Clear depot cache</source>
        <translation>清除倉庫緩存</translation>
    </message>
    <message>
        <source>Clear the depot cache manually. This may be useful if you encounter issues with downloading mods through SteamCMD.</source>
        <translation>手動清除倉庫緩存。當通過SteamCMD下載模組遇到問題時，這一操作可能會非常有用。</translation>
    </message>
    <message>
        <source>Import .acf</source>
        <translation>導入 .acf</translation>
    </message>
    <message>
        <source>Delete .acf</source>
        <translation>刪除 .acf</translation>
    </message>
    <message>
        <source>Install SteamCMD</source>
        <translation>安裝 SteamCMD</translation>
    </message>
    <message>
        <source>todds</source>
        <translation>托茲</translation>
    </message>
    <message>
        <source>Quality preset</source>
        <translation>品質預設</translation>
    </message>
    <message>
        <source>Optimized - Recommended for RimWorld</source>
        <translation>優化 - 推薦用於 RimWorld</translation>
    </message>
    <message>
        <source>If -p as in path is not specified, path from current active or all mods selection will be used.</source>
        <translation>如果未指定路徑中的 -p，則將使用目前活動路徑或所有 mods 選擇。</translation>
    </message>
    <message>
        <source>When optimizing textures</source>
        <translation>優化紋理時</translation>
    </message>
    <message>
        <source>Optimize active mods only</source>
        <translation>僅優化啟用的模組</translation>
    </message>
    <message>
        <source>Optimize all mods</source>
        <translation>優化所有模組</translation>
    </message>
    <message>
        <source>Enable dry-run mode</source>
        <translation>啟用模擬運行模式</translation>
    </message>
    <message>
        <source>Overwrite existing optimized textures</source>
        <translation>覆蓋已經優化的紋理</translation>
    </message>
    <message>
        <source>Automatically run todds before launching the game</source>
        <translation>啟動遊戲前自動運行 todds</translation>
    </message>
    <message>
        <source>Text Editor command location</source>
        <translation>文字編輯器命令位置</translation>
    </message>
    <message>
        <source>Profile Settings</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Profile Format</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Theme Settings</source>
        <translation>主題設定</translation>
    </message>
    <message>
        <source>Enable to use theme / stylesheet instead of system Theme</source>
        <translation>&quot;啟用主題/樣式表而非系統預設主題&quot;</translation>
    </message>
    <message>
        <source>Open Theme Location</source>
        <translation>開啟主題路徑</translation>
    </message>
    <message>
        <source>The RimSort - Modern UI profile uses this theme&apos;s colors as well.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort - Modern UI profile</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Active Columns (6 slots)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Slot {number}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The column shown in this slot</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Categories (collapsible mod groups)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Categories file</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Mod list row background</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>How the rows of the mods table are told apart.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Category divider style</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>How a category&apos;s divider is drawn: a flat block of the category&apos;s color, or a neon gradient band.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Category text format</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Where a category&apos;s name sits in its divider.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Active mod style</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Panel Customization</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Panel Width</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>What the center panel does when the window leaves it too little room: keep its width, scroll sideways, or both.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Column Sizes</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Automatic sizes the columns for you; Manual lets you drag their edges in the header.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Font Family</source>
        <translation>字體</translation>
    </message>
    <message>
        <source>Font Size</source>
        <translation>字體大小</translation>
    </message>
    <message>
        <source>Classic Color Visibility</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Show the colors you picked for mods yourself in the Modern UI&apos;s lists. Unticked they are kept but hidden, so the lists stay easy to read.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The sound RimSort plays when a message box appears. System default leaves it to the operating system, at the system&apos;s volume. Each of RimSort&apos;s sets has tones of its own.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Select Language (Restart required to apply changes)</source>
        <translation>選擇語言（需要重新啟動以應用更改）</translation>
    </message>
    <message>
        <source>RimSort restart required for some settings</source>
        <translation>某些設定需要重新啟動 RimSort</translation>
    </message>
    <message>
        <source>What each column of the mods table shows, from left to right. A preset fills the slots with its own columns, and the slots you then set are kept as that preset&apos;s.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Fill the slots below with these columns</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The file that lists your categories and the mods in them. It lives beside RimSort&apos;s other databases, in one place for every profile.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>List Styles</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>How the Modern UI draws the rows of its lists, the category dividers and their text, and the mark of an active mod. The colors come from the theme chosen under Theme Settings.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>How active mods are marked in the list on the right.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Constrain dialogues to main window monitor</source>
        <translation>將對話限製到主窗口監視器</translation>
    </message>
    <message>
        <source>Main Window Launch State</source>
        <translation>主視窗啟動狀態</translation>
    </message>
    <message>
        <source>Browser Window Launch State</source>
        <translation>瀏覽器視窗啟動狀態</translation>
    </message>
    <message>
        <source>Settings Window Launch State</source>
        <translation>設定視窗啟動狀態</translation>
    </message>
    <message>
        <source>Custom Width:</source>
        <translation>定制寬度：</translation>
    </message>
    <message>
        <source>Custom Height:</source>
        <translation>客製化高度：</translation>
    </message>
    <message>
        <source>Accessibility</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Font Settings</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The font RimSort&apos;s text is drawn in.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The size RimSort&apos;s text is drawn in, in points.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Correct RimSort&apos;s colors for this kind of color vision deficiency, so that colors stay apart.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Which of a mod&apos;s marks the lists draw: its color, its symbol, or both.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Draw a mod&apos;s symbol in the mod&apos;s color instead of the color of its name.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Keep the Save button from blinking while there are changes to save.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Alert Sounds</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>How loud RimSort&apos;s own alert sounds play.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Preview</source>
        <translation type="unfinished">預覽</translation>
    </message>
    <message>
        <source>Play the chosen alert sound once.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Language Setting</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Advanced</source>
        <translation>高級</translation>
    </message>
    <message>
        <source>Enable debug logging</source>
        <translation>啟用調試日誌</translation>
    </message>
    <message>
        <source>Enable watchdog file monitor daemon</source>
        <translation>啟用文件監護進程</translation>
    </message>
    <message>
        <source>Hide invalid mods when filtering</source>
        <translation>篩選模組時隱藏無效模組</translation>
    </message>
    <message>
        <source>Show duplicate mods warning</source>
        <translation>顯示重複模組警告</translation>
    </message>
    <message>
        <source>Check for mod updates on refresh</source>
        <translation>重新整理時檢查模組更新</translation>
    </message>
    <message>
        <source>Enable Steam client integration</source>
        <translation>啟用 Steam 客戶端集成</translation>
    </message>
    <message>
        <source>Download missing mods automatically</source>
        <translation>自動下載缺失的模組</translation>
    </message>
    <message>
        <source>Appearance</source>
        <translation>外貌</translation>
    </message>
    <message>
        <source>Disable Save button blinking</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Render Unity Rich Text in mod descriptions</source>
        <translation>在模組描述中渲染 Unity 富文本</translation>
    </message>
    <message>
        <source>Enable this option to render Unity Rich Text in mod descriptions. Images will not be displayed.</source>
        <translation>啟用此選項將在模組描述中渲染 Unity 富文本，圖片不會顯示。</translation>
    </message>
    <message>
        <source>Open the folder that holds this file</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Alert sounds</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Volume</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Animation Reductions</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Color Vision</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Color blindness</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Colored Symbols</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Update databases on startup</source>
        <translation>啟動時更新資料庫</translation>
    </message>
    <message>
        <source>Enable this option to automatically update enabled databases when RimSort starts. This will check for updates and download them if available.</source>
        <translation>啟用此選項將在 RimSort 啟動時自動更新啟用的資料庫。這將檢查更新並在可用時下載它們。</translation>
    </message>
    <message>
        <source>Rentry Auth:</source>
        <translation>Rentry 授權：</translation>
    </message>
    <message>
        <source>Obtain rentry auth code by emailing: support@rentry.co</source>
        <translation>通過發送郵件至 support@rentry.co 獲取 Rentry 授權碼</translation>
    </message>
    <message>
        <source>GitHub username:</source>
        <translation>Github 用戶名</translation>
    </message>
    <message>
        <source>GitHub personal access token:</source>
        <translation>GitHub 個人訪問令牌</translation>
    </message>
    <message>
        <source>Edit Game Run Arguments:</source>
        <translation>編輯遊戲啟動參數：</translation>
    </message>
    <message>
        <source>Maximized</source>
        <translation>最大化</translation>
    </message>
    <message>
        <source>Normal</source>
        <translation>普通</translation>
    </message>
    <message>
        <source>Custom size</source>
        <translation>自定義大小</translation>
    </message>
    <message>
        <source>Delete before update</source>
        <translation>更新前刪除模組</translation>
    </message>
    <message>
        <source>This is useful if you want to ensure clean mod updates.</source>
        <translation>如果你想確保模組乾淨更新，請啟用該選項。</translation>
    </message>
    <message>
        <source>Should be like: C:\Program Files (x86)\Steam\steamapps\common\RimWorld</source>
        <translation>路徑應類似於：C:\Program Files (x86)\Steam\steamapps\common\RimWorld</translation>
    </message>
    <message>
        <source>Should be like: C:\Users\UserName\AppData\LocalLow\Ludeon Studios\RimWorld by Ludeon Studios\Config</source>
        <translation>路徑應類似於：C:\Users\用戶名\AppData\LocalLow\Ludeon Studios\RimWorld by Ludeon Studios\Config</translation>
    </message>
    <message>
        <source>Only if you use steam should be like: C:\Program Files (x86)\Steam\steamapps\workshop\content\294100</source>
        <translation>僅在使用Steam時路徑應類似於：C:\Program Files (x86)\Steam\steamapps\workshop\content\294100</translation>
    </message>
    <message>
        <source>should be like: C:\Program Files (x86)\Steam\steamapps\common\Rimworld\Mods</source>
        <translation>路徑應類似於：C:\Program Files (x86)\Steam\steamapps\common\RimWorld\Mods</translation>
    </message>
    <message>
        <source>Launch game via Steam protocol (enables Steam overlay)</source>
        <translation>通過 Steam 協議啟動遊戲（啟用 Steam 覆蓋）</translation>
    </message>
    <message>
        <source>If enabled, RimSort will launch the game using the Steam protocol (steam://rungameid/294100) instead of directly running the executable. This enables the Steam overlay. Note: This requires Steam to be running and will ignore custom launch arguments.</source>
        <translation>如果啟用，RimSort 將使用 Steam 協議 (steam://rungameid/294100) 啟動遊戲，而不是直接運行可執行文件。這將啟用 Steam 覆蓋。注意：這需要 Steam 正在運行，並且將忽略自定義啟動參數。</translation>
    </message>
    <message>
        <source>Enter launch options using Steam-style syntax with optional %command% placeholder:

 Basic examples (game arguments only):

   -logfile /tmp/log -popupwindow

   -savedatafolder=/path/to/savedata

 Advanced examples (with %command%, env vars, wrappers):

   PROTON_LOG=1 %command%

   gamemoderun %command% -logfile /tmp/log

   DXVK_HUD=1 mangohud %command% -popupwindow

 NOTE: wrapper commands will be ignored on macOS

 NOTE: These arguments are ignored if &apos;Launch game via Steam protocol&apos; is enabled</source>
        <translation>使用 Steam 風格的語法和可選的 %command% 佔位符輸入啟動選項：

 基本示例（僅限遊戲參數）：

   -logfile /tmp/log -popupwindow

   -savedatafolder=/路徑/到/savedata

 高級示例（使用 %command%、環境變量、包裝器）：

   PROTON_LOG=1%命令%

   gamemoderun %command% -logfile /tmp/log

   DXVK_HUD=1 mangohud %command% -popupwindow

 注意：包裝命令在 macOS 上將被忽略

 注意：如果啟用“通過 Steam 協議啟動遊戲”，這些參數將被忽略</translation>
    </message>
    <message>
        <source>Enable editing</source>
        <translation>啟用編輯</translation>
    </message>
    <message>
        <source>This enables the editing of the time limit for Aux Metadata DB data deletion.</source>
        <translation>這將啟用對輔助元數據資料庫數據刪除時間限制的編輯。</translation>
    </message>
    <message>
        <source>Alphabetical sorting may produce incorrect results with complex mod lists. Topological sorting is recommended.</source>
        <translation>對於複雜的 mod 列表，按字母順序排序可能會產生不正確的結果。建議採用拓樸排序。</translation>
    </message>
    <message>
        <source>(Deprecated — use Topological instead)</source>
        <translation>（已棄用 - 使用拓樸代替）</translation>
    </message>
    <message>
        <source>How RimSort&apos;s main window is laid out. The Modern UI shows every mod in one table grouped by category.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The profile format takes effect after RimSort restarts. OK offers the restart when it changed.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>To add your own theme / stylesheet 

1) Create a new-folder in &apos;themes&apos; folder in your &apos;RimSort&apos; config folder 
2) Using the default &apos;RimPy&apos; theme copy it to the folder you created 
3) Edit the copied &apos;style.qss&apos; as per your imagination 
4) Start &apos;RimSort&apos; and select your theme from dropdown 
5) Click &apos;ok&apos; to save settings and apply the selected theme 

NOTE 
Name of folder will be used as name of the theme and any invalid theme will be ignored 
</source>
        <translation>要添加自定義主題/樣式表

1) 在你的&apos;RimSort&apos;配置資料夾中的&apos;themes&apos;資料夾內新建一個資料夾
2) 將預設的&apos;RimPy&apos;主題複製到你創建的資料夾中
3) 根據你的創意編輯複製的&apos;style.qss&apos;文件
4) 啟動&apos;RimSort&apos;並從下拉菜單中選擇你的主題
5) 點擊&apos;確定&apos;保存設置並應用所選主題 

注意
資料夾名稱將用作主題名稱，任何無效主題將被忽略
</translation>
    </message>
    <message>
        <source>Apply mod coloring to background instead of text</source>
        <translation>將模組著色應用於背景而不是文本</translation>
    </message>
    <message>
        <source>Min is {MIN_SIZE} and Max is {MAX_SIZE}. Values outside this range will be reset to defaults.</source>
        <translation>最小值為 {MIN_SIZE}，最大值為 {MAX_SIZE}。超出此範圍的值將重置為預設值。</translation>
    </message>
    <message>
        <source>Compare mod lists with the recent save file</source>
        <translation>將模組列表與最近的存檔文件進行比較</translation>
    </message>
    <message>
        <source>Clear also moves DLC</source>
        <translation>清除也會移動DLC</translation>
    </message>
    <message>
        <source>Custom todds command</source>
        <translation>自定義 todds 命令</translation>
    </message>
    <message>
        <source>eg: {todds_example}</source>
        <translation>例如：{todds_example}</translation>
    </message>
    <message>
        <source>Automatically delete .dds files if no corresponding .png file exists</source>
        <translation>自動刪除沒有對應 .png 文件的 .dds 文件</translation>
    </message>
    <message>
        <source>This will delete .dds files that are not paired with a .png file,

This checks may take few seconds depending on the number of .dds files present.</source>
        <translation>刪除沒有對應 .png 文件的 .dds 文件。

根據 .dds 文件數量，檢查可能需要幾秒鐘。</translation>
    </message>
    <message>
        <source>Prefer versioned About.xml tags over base tags</source>
        <translation>優先使用帶版本資訊的 About.xml 標籤，而不是基礎標籤。</translation>
    </message>
    <message>
        <source>External Tools</source>
        <translation>外部工具</translation>
    </message>
    <message>
        <source>Additional Arguments (Opening Folders)</source>
        <translation>額外參數（開啟資料夾）</translation>
    </message>
    <message>
        <source>Additional Arguments (Opening Single File)</source>
        <translation>額外參數（開啟單一檔案）</translation>
    </message>
    <message>
        <source>Use alternativePackageIds as satisfying dependencies</source>
        <translation>使用替代packageids作為令人滿意的依賴項</translation>
    </message>
    <message>
        <source>If enabled, an alternativePackageIds entry in About.xml can satisfy a mod&apos;s dependency when the main dependency is missing. 
E.g., &apos;oels.vehiclemapframework&apos;, alternatives: &apos;oels.vehiclemapframework.dev&apos;</source>
        <translation>如果啟用了，則在about.xml中的替代packageIdS條目可以滿足MOD的依賴項時，當丟失主要依賴關係時。
例如，&apos;oels。</translation>
    </message>
    <message>
        <source>Include mod notes in mod name search filter</source>
        <translation>在 Mod 名稱搜尋篩選器中包含 Mod 註釋</translation>
    </message>
    <message>
        <source>This option will include searching mod notes when searching by mod name.</source>
        <translation>此選項將包括在按模組名稱搜尋時搜尋模組註釋。</translation>
    </message>
    <message>
        <source>Create backup before RimSort update</source>
        <translation>在Rimsort更新之前創建備份</translation>
    </message>
    <message>
        <source>Recommended to keep this enabled as it creates a backup before updating RimSort, This helps prevent any unwanted changes or data getting deleted.</source>
        <translation>建議在更新Rimsort之前創建備份時保持啟用，這有助於防止任何不必要的更改或數據被刪除。</translation>
    </message>
    <message>
        <source>Maximum number of backups to keep:</source>
        <translation>保留最大備份數：</translation>
    </message>
    <message>
        <source>Restart Needed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Some of the saved settings take effect after a restart. Restart RimSort now to apply them?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Colors</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Symbols</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Both</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>System default</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Chimes</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Melodic</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Softer</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Standard</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Alerts</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Category</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Mod Version</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Game Version</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Author</source>
        <translation type="unfinished">作者</translation>
    </message>
    <message>
        <source>Modified Time</source>
        <translation type="unfinished">修改時間</translation>
    </message>
    <message>
        <source>Workshop Updated</source>
        <translation type="unfinished">研討會已更新</translation>
    </message>
    <message>
        <source>Folder Size</source>
        <translation type="unfinished">資料夾大小</translation>
    </message>
    <message>
        <source>PackageId</source>
        <translation type="unfinished">包名</translation>
    </message>
    <message>
        <source>Plain</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Striped</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Solid</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Neon</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Left</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Center</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Right</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Default</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Double Gradient</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Fixed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Horizontal Scrollbar</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Manual</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Automatic</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The everyday set: the alerts, the mod&apos;s version, its author, when it changed and its size.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Versions</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>For keeping mods current: both versions beside the alerts, with wide names.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Full</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Every detail at once in six columns, for a wide window.</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>SettingsFailureDialog</name>
    <message>
        <source>Open Settings</source>
        <translation>開啟設置</translation>
    </message>
    <message>
        <source>Your RimSort settings file is corrupt.
Please choose one of the following options to proceed.</source>
        <translation>你的 RimSort 設置文件已損壞。
請選擇以下選項之一繼續。</translation>
    </message>
    <message>
        <source>Unable to parse settings file!</source>
        <translation>無法解析設定檔！</translation>
    </message>
    <message>
        <source>Open Settings Folder</source>
        <translation>開啟設置資料夾</translation>
    </message>
    <message>
        <source>Reset Settings</source>
        <translation>重置設置</translation>
    </message>
    <message>
        <source>Exit RimSort</source>
        <translation>退出 RimSort</translation>
    </message>
</context>
<context>
    <name>Status</name>
    <message>
        <source>Update available</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Restored mod list to last saved ModsConfig.xml state</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>SteamBrowser</name>
    <message>
        <source>Add Mods by Workshop ID</source>
        <translation>按創意工坊 ID 新增模組</translation>
    </message>
    <message>
        <source>Mod Downloader</source>
        <translation>模組下載器</translation>
    </message>
    <message>
        <source>Add to List</source>
        <translation>添加到列表</translation>
    </message>
    <message>
        <source>Clear List</source>
        <translation>清空列表</translation>
    </message>
    <message>
        <source>Download mod(s) (SteamCMD)</source>
        <translation>下載模組（SteamCMD）</translation>
    </message>
    <message>
        <source>Download mod(s) (Steam app)</source>
        <translation>下載模組（Steam app）</translation>
    </message>
    <message>
        <source>Add to list</source>
        <translation>添加到列表</translation>
    </message>
    <message>
        <source>Enter one or more Workshop IDs (one per line or separated by commas):</source>
        <translation>輸入一個或多個創意工坊 ID（每行一個或以逗號分隔）：</translation>
    </message>
    <message>
        <source>No publishedfileid found</source>
        <translation>找不到發佈文件 ID</translation>
    </message>
    <message>
        <source>Unable to parse publishedfileid from url, Please check if url is in the correct format</source>
        <translation>無法從鏈接解析發佈文件 ID，請檢查鏈接是否正確的格式</translation>
    </message>
    <message>
        <source>Add Collection</source>
        <translation>添加合集</translation>
    </message>
    <message>
        <source>How would you like to add the collection?</source>
        <translation>你想如何添加該合集？</translation>
    </message>
    <message>
        <source>You can choose to add all mods from the collection or only the ones you don&apos;t have installed.</source>
        <translation>你可以選擇添加合集中的所有模組，或者只添加你沒有安裝的模組。</translation>
    </message>
    <message>
        <source>Add All Mods</source>
        <translation>添加所有模組</translation>
    </message>
    <message>
        <source>Add Missing Mods</source>
        <translation>添加缺失的模組</translation>
    </message>
    <message>
        <source>SteamCMD downloader</source>
        <translation>SteamCMD 下載器</translation>
    </message>
    <message>
        <source>Empty list of mods returned, unable to add collection to list!</source>
        <translation>返回的模組列表為空，無法將合集添加到列表中！</translation>
    </message>
    <message>
        <source>Please reach out to us on Github Issues page or&lt;br&gt;#rimsort-testing on the Rocketman/CAI discord</source>
        <translation>請透過 Github 問題頁面或&lt;br&gt;關於 Rocketman/CAI 不和諧的#rimsort-testing 與我們聯繫</translation>
    </message>
    <message>
        <source>You already have these mods in your download list!</source>
        <translation>你的下載列表中已經有這些模組！</translation>
    </message>
    <message>
        <source>Skipping the following mods which are already present in your download list!</source>
        <translation>略過已經存在於你的下載列表中的模組！</translation>
    </message>
    <message>
        <source>Remove mod from list</source>
        <translation>從列表中移除模組</translation>
    </message>
</context>
<context>
    <name>SteamcmdInterface</name>
    <message>
        <source>RimSort - SteamCMD setup</source>
        <translation>RimSort - SteamCMD 安裝</translation>
    </message>
    <message>
        <source>RimSort was unable to find SteamCMD installed in the configured prefix:&lt;br&gt;</source>
        <translation>RimSort 無法找到安裝在設定的前綴中的 SteamCMD：&lt;br&gt;</translation>
    </message>
    <message>
        <source>Do you want to setup SteamCMD?</source>
        <translation>你想設置 SteamCMD 嗎？</translation>
    </message>
    <message>
        <source>Depot Cache Cleared</source>
        <translation>倉庫緩存已清除</translation>
    </message>
    <message>
        <source>SteamCMD depot cache was already cleared.</source>
        <translation>倉庫緩存已清除</translation>
    </message>
    <message>
        <source>SteamCMD depot cache has been cleared.</source>
        <translation>倉庫緩存已清除</translation>
    </message>
    <message>
        <source>SteamCMD cannot run on this system</source>
        <translation>SteamCMD 無法在此系統上運行</translation>
    </message>
    <message>
        <source>SteamCMD is installed but cannot be executed on this system.</source>
        <translation>SteamCMD 已安裝，但無法在此系統上執行。</translation>
    </message>
    <message>
        <source>The SteamCMD binary needs a 32-bit system library that is not installed:&lt;br&gt;&lt;b&gt;{loader}&lt;/b&gt;&lt;br&gt;&lt;br&gt;Install the 32-bit runtime for your distribution, usually:&lt;br&gt;&lt;b&gt;{hint}&lt;/b&gt;</source>
        <translation>SteamCMD 二進位檔案需要未安裝的 32 位元系統函式庫：&lt;br&gt;&lt;b&gt;{loader}&lt;/b&gt;&lt;br&gt;&lt;br&gt;為您的發行版安裝 32 位元執行時，通常：&lt;br&gt;&lt;b&gt;{hint}&lt;/b&gt;</translation>
    </message>
    <message>
        <source>SteamCMD binary: {binary}</source>
        <translation>SteamCMD 二進位檔案： {binary}</translation>
    </message>
    <message>
        <source>Re-create Symlink?</source>
        <translation>重新創建符號鏈接？</translation>
    </message>
    <message>
        <source>An existing symlink already exists. Would you like to delete and re-create the symlink?</source>
        <translation>一個現有的符號鏈接已經存在。你想刪除並重新創建符號鏈接嗎？</translation>
    </message>
    <message>
        <source>The symlink makes SteamCMD download mods to the local mods folder and is required for SteamCMD mod downloads to work correctly.</source>
        <translation>符號鏈接使 SteamCMD 將模組下載到本地模組資料夾，並確保 SteamCMD 模組下載正常工作。</translation>
    </message>
    <message>
        <source>Existing symlink: {symlink_destination_path}&lt;br&gt;&lt;br&gt;New symlink:&lt;br&gt;[{symlink_source_path}] -&gt; </source>
        <translation>現有符號連結：{symlink_destination_path}&lt;br&gt;&lt;br&gt;新符號連結：&lt;br&gt;[{symlink_source_path}] -&gt;</translation>
    </message>
    <message>
        <source>Existing destination: {symlink_destination_path}&lt;br&gt;&lt;br&gt;New symlink:&lt;br&gt;[{symlink_source_path}] -&gt; </source>
        <translation>現有目標：{symlink_destination_path}&lt;br&gt;&lt;br&gt;新符號連結：&lt;br&gt;[{symlink_source_path}] -&gt;</translation>
    </message>
    <message>
        <source>New symlink:&lt;br&gt;[{symlink_source_path}] -&gt; </source>
        <translation>新符號連結：&lt;br&gt;[{symlink_source_path}] -&gt;</translation>
    </message>
    <message>
        <source>The symlink destination path already exists. Would you like to remove the existing destination and create a new symlink in it&apos;s place?</source>
        <translation>符號鏈接目標路徑已經存在。你想刪除現有的目標並創建一個新的符號鏈接嗎？</translation>
    </message>
    <message>
        <source>Create Symlink?</source>
        <translation>創建符號鏈接？</translation>
    </message>
    <message>
        <source>Do you want to create a symlink?</source>
        <translation>你想創建一個符號鏈接嗎？</translation>
    </message>
    <message>
        <source>&amp;Yes</source>
        <translation>&amp;是</translation>
    </message>
    <message>
        <source>&amp;Don&apos;t Ask Again</source>
        <translation>&amp;不再詢問</translation>
    </message>
</context>
<context>
    <name>SteamworksInterface</name>
    <message>
        <source>Steam Not Detected</source>
        <translation>未檢測到蒸汽</translation>
    </message>
    <message>
        <source>Steam Integration Unavailable</source>
        <translation>Steam 整合不可用</translation>
    </message>
    <message>
        <source>RimSort could not detect Steam client or it may be unresponsive.&lt;br&gt;&lt;br&gt;Please make sure Steam is installed and running.&lt;br&gt;&lt;br&gt;If you are a Steam user, please check that Steam is running and that you are logged in.&lt;br&gt;&lt;br&gt;Try restarting Steam.</source>
        <translation>RimSort 無法偵測到 Steam 用戶端，或者可能沒有回應。 &lt;br&gt;&lt;br&gt;請確保 Steam 已安裝並正在運作。 &lt;br&gt;&lt;br&gt;如果您是 Steam 用戶，請檢查 Steam 是否正在運行並且您是否已登入。 &lt;br&gt;&lt;br&gt;嘗試重新啟動 Steam。</translation>
    </message>
    <message>
        <source>If you are still facing issues even after Steam is installed and running, please report this issue to https://github.com/RimSort/RimSort/issues</source>
        <translation>如果在安裝並執行 Steam 後您仍然遇到問題，請將此問題回報給 https://github.com/RimSort/RimSort/issues</translation>
    </message>
    <message>
        <source>Snap Steam Detected</source>
        <translation>偵測到突然蒸汽</translation>
    </message>
    <message>
        <source>For full Steam support, please install native Steam from the official repository.</source>
        <translation>要獲得完整的 Steam 支持，請從官方存儲庫安裝本機 Steam。</translation>
    </message>
    <message>
        <source>Snap Steam is sandboxed and incompatible with Steamworks API</source>
        <translation>Snap Steam 是沙盒的，與 Steamworks API 不相容</translation>
    </message>
</context>
<context>
    <name>SymbolDialog</name>
    <message>
        <source>Select Symbol</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Custom symbols</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Import symbol...</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Remove symbol</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No symbol</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Import a symbol into slot {number}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Selected: {name}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Import symbol</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Images</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>That file could not be read as an image.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>All sixteen custom slots hold a symbol. Remove one first.</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>Symbols</name>
    <message>
        <source>Circle</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Ring</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Square</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Frame</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Triangle</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Triangle outline</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Diamond</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Diamond outline</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Star</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Star outline</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Heart</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Moon</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Sun</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Bolt</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Cross</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Check</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Drop</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Leaf</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Flag</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Arrow</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Hexagon</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Target</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Clover</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Anchor</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Letter {letter}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Digit {digit}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Custom symbol {number}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No symbol</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>TagEditDialog</name>
    <message>
        <source>Select existing tags and/or enter new tags separated by commas:</source>
        <translation>選擇現有標籤和/或輸入以逗號分隔的新標籤：</translation>
    </message>
    <message>
        <source>new-tag, qol, framework</source>
        <translation>新標籤、品質、框架</translation>
    </message>
    <message>
        <source>Select all</source>
        <translation>選擇全部</translation>
    </message>
    <message>
        <source>Select none</source>
        <translation>不選擇</translation>
    </message>
    <message>
        <source>OK</source>
        <translation>好的</translation>
    </message>
    <message>
        <source>Cancel</source>
        <translation>取消</translation>
    </message>
</context>
<context>
    <name>TaskProgressWindow</name>
    <message>
        <source>Cancel</source>
        <translation>取消</translation>
    </message>
</context>
<context>
    <name>ThemeController</name>
    <message>
        <source>Theme path Error</source>
        <translation>主題路徑錯誤</translation>
    </message>
    <message>
        <source>Stylesheet path does not exist for theme &apos;{theme_name}&apos; Resetting to default theme &apos;{default_theme}&apos;.</source>
        <translation>主題 &apos;{theme_name}&apos; 的樣式表路徑不存在，重置為預設主題 &apos;{default_theme}&apos;。</translation>
    </message>
    <message>
        <source>Theme Error</source>
        <translation>主題錯誤</translation>
    </message>
    <message>
        <source>Failed to apply theme: {selected_theme_name},Resetting to default theme: {self.default_theme}</source>
        <translation>應用主題失敗：{selected_theme_name}，重置為預設主題：{self.default_theme}</translation>
    </message>
</context>
<context>
    <name>ToddsInterface</name>
    <message>
        <source>ERROR: todds was not found. If you are running from source, please ensure you have followed the correct steps in the {development_guide_url} 

Please reach out to us for support at: {support_url}</source>
        <translation>錯誤：未找到 todds。如果你是從源碼運行，請確保已按照 {development_guide_url} 中的正確步驟操作。

如需幫助，請通過以下地址聯繫我們：{support_url}</translation>
    </message>
</context>
<context>
    <name>TroubleshootingController</name>
    <message>
        <source>Process complete</source>
        <translation>處理完成</translation>
    </message>
    <message>
        <source>Process complete, wait for steam to complete further process.</source>
        <translation>處理完成，請等待 Steam 完成後續操作。</translation>
    </message>
    <message>
        <source>Steam Launch Failed</source>
        <translation>Steam 啟動失敗</translation>
    </message>
    <message>
        <source>Steam Workshop Redownload</source>
        <translation>Steam 工作坊重新下載</translation>
    </message>
    <message>
        <source>Deleted all files in the {config_dir} successfully.</source>
        <translation>已成功刪除 {config_dir} 中的所有文件。</translation>
    </message>
    <message>
        <source>No files found in {config_dir} for deletion.</source>
        <translation>在 {config_dir} 中未找到要刪除的文件。</translation>
    </message>
    <message>
        <source>Deleted {item} successfully.</source>
        <translation>已成功刪除 {item}。</translation>
    </message>
    <message>
        <source>Confirm Changes</source>
        <translation>確認更改</translation>
    </message>
    <message>
        <source>Are you sure you want to apply these changes? This cannot be undone.</source>
        <translation>你確定要應用這些更改嗎？此操作無法撤消。</translation>
    </message>
    <message>
        <source>This will delete the selected files. Make sure you have backups if needed.</source>
        <translation>這將刪除選定的文件。確保你有備份，如果需要的話。</translation>
    </message>
    <message>
        <source>Game content not found</source>
        <translation>找不到遊戲內容</translation>
    </message>
    <message>
        <source>Cannot clear local mods until the game content location is resolved.</source>
        <translation>在解決遊戲內容位置之前無法清除本機模組。</translation>
    </message>
    <message>
        <source>Confirm Clear</source>
        <translation>確認清除</translation>
    </message>
    <message>
        <source>Successfully deleted all mods and resetting ModsConfig.xml to vanilla state.</source>
        <translation>已成功刪除所有模組，並將 ModsConfig.xml 重置為原版狀態。</translation>
    </message>
    <message>
        <source>Error</source>
        <translation>錯誤</translation>
    </message>
    <message>
        <source>Failed to reset ModsConfig.xml.</source>
        <translation>重置 ModsConfig.xml 失敗</translation>
    </message>
    <message>
        <source>Export failed</source>
        <translation>導出失敗</translation>
    </message>
    <message>
        <source>{mods_config} does not exist, skipping mod export.</source>
        <translation>{mods_config} 不存在，略過模組導出。</translation>
    </message>
    <message>
        <source>Export Mod List</source>
        <translation>導出模組列表</translation>
    </message>
    <message>
        <source>The selected file is not a valid mod list file.&lt;br&gt;Expected RimWorld ModsConfig XML or RimSort JSON export.&lt;br&gt;Details: {e}</source>
        <translation>所選檔案不是有效的 Mod 清單檔案。 &lt;br&gt;預期為 RimWorld ModsConfig XML 或 RimSort JSON 匯出。 &lt;br&gt;詳細資料：{e}</translation>
    </message>
    <message>
        <source>The selected file is not a valid mod list file.&lt;br&gt;Details: {e}</source>
        <translation>所選檔案不是有效的模組清單檔案。 &lt;br&gt;詳細資訊：{e}</translation>
    </message>
    <message>
        <source>Successfully deleted Steam&apos;s downloading folder.&lt;br&gt;Restart Steam for the changes to take effect.</source>
        <translation>已成功刪除 Steam 的下載資料夾。 &lt;br&gt;重新啟動 Steam 以使變更生效。</translation>
    </message>
    <message>
        <source>Could not delete Steam&apos;s downloading folder.&lt;br&gt;Please delete it manually: Steam/steamapps/downloading&lt;br&gt;Details: {e}</source>
        <translation>無法刪除 Steam 的下載資料夾。 &lt;br&gt;請手動移除：Steam/steamapps/downloading&lt;br&gt;詳細資料：{e}</translation>
    </message>
    <message>
        <source>No installed games found in this Steam library folder.&lt;br&gt;You may have games installed in a different Steam library folder or drive.</source>
        <translation>在此 Steam 庫資料夾中找不到已安裝的遊戲。 &lt;br&gt;您可能在其他 Steam 庫資料夾或磁碟機中安裝了遊戲。</translation>
    </message>
    <message>
        <source>This will verify all {len} games in your Steam library.&lt;br&gt;This may take a while. Continue?</source>
        <translation>這將驗證您的 Steam 庫中的所有 {len} 遊戲。 &lt;br&gt;這可能需要一段時間。繼續？</translation>
    </message>
    <message>
        <source>Steam will now verify {len} games.&lt;br&gt;You can monitor progress in the Steam client.</source>
        <translation>Steam 現在將驗證 {len} 個遊戲。 &lt;br&gt;您可以在 Steam 用戶端中監控進度。</translation>
    </message>
    <message>
        <source>Could not repair Steam library.&lt;br&gt;Please verify your games manually through Steam.&lt;br&gt;Details: {e}</source>
        <translation>無法修復 Steam 庫。 &lt;br&gt;請透過 Steam 手動驗證您的遊戲。 &lt;br&gt;詳細資訊：{e}</translation>
    </message>
    <message>
        <source>ACF File Not Found</source>
        <translation>未找到 ACF 文件</translation>
    </message>
    <message>
        <source>Could not find the Steam Workshop ACF file at:&lt;br&gt;{acf_path}</source>
        <translation>在以下位置找不到 Steam 創意工坊 ACF 檔案：&lt;br&gt;{acf_path}</translation>
    </message>
    <message>
        <source>This will remove stale workshop entries from the ACF metadata file for mods that no longer exist on disk.&lt;br&gt;&lt;br&gt;A backup will be created before any changes are made.&lt;br&gt;&lt;br&gt;Continue?</source>
        <translation>這將從 ACF 元資料檔案中刪除磁碟上不再存在的模組的陳舊創意工坊條目。 &lt;br&gt;&lt;br&gt;在進行任何變更之前將建立備份。 &lt;br&gt;&lt;br&gt;繼續嗎？</translation>
    </message>
    <message>
        <source>Clean Orphaned Workshop Items</source>
        <translation>清理孤兒工坊物品</translation>
    </message>
    <message>
        <source>Cleanup Complete</source>
        <translation>清理完成</translation>
    </message>
    <message>
        <source>Removed {count} orphaned workshop entries.</source>
        <translation>刪除了 {count} 個孤立的創意工坊條目。</translation>
    </message>
    <message>
        <source>No Orphans Found</source>
        <translation>未發現孤兒</translation>
    </message>
    <message>
        <source>No orphaned workshop entries were found. The ACF file is clean.</source>
        <translation>未找到孤立的研討會條目。 ACF 檔案是乾淨的。</translation>
    </message>
    <message>
        <source>Cleanup Failed</source>
        <translation>清理失敗</translation>
    </message>
    <message>
        <source>Failed to clean orphaned workshop items.</source>
        <translation>無法清理廢棄的工坊物品。</translation>
    </message>
    <message>
        <source>Location Error</source>
        <translation>路徑錯誤</translation>
    </message>
    <message>
        <source>Confirm Export</source>
        <translation>確認導出</translation>
    </message>
    <message>
        <source>Could not automatically start game installation through Steam.&lt;br&gt;&lt;br&gt;Please manually verify/install the game through Steam.</source>
        <translation>無法透過 Steam 自動啟動遊戲安裝。 &lt;br&gt;&lt;br&gt;請透過 Steam 手動驗證/安裝遊戲。</translation>
    </message>
    <message>
        <source>Deleted all files in the Steam mods directory.&lt;br&gt;&lt;br&gt; Trying to restart Steam to trigger automatic redownload of subscribed mods.</source>
        <translation>刪除了 Steam mods 目錄中的所有檔案。 &lt;br&gt;&lt;br&gt; 嘗試重新啟動 Steam 以觸發訂閱 mods 的自動重新下載。</translation>
    </message>
    <message>
        <source>Mods have been deleted. Please restart Steam to trigger automatic redownload of subscribed mods.&lt;br&gt;&lt;br&gt;If mods don&apos;t download automatically, try:&lt;br&gt;1. Restart Steam&lt;br&gt;2. Verify game files in Steam&lt;br&gt;3. Visit the Workshop page of each mod</source>
        <translation>模組已被刪除。請重新啟動 Steam 以觸發自動重新下載已訂閱的模組。 &lt;br&gt;&lt;br&gt;如果模組未自動下載，請嘗試：&lt;br&gt;1.重新啟動 Steam&lt;br&gt;2。驗證 Steam 中的遊戲檔案&lt;br&gt;3。造訪每個模組的創意工坊頁面</translation>
    </message>
    <message>
        <source>Are you sure you want to delete all mods?&lt;br&gt;&lt;br&gt;WARNING: This will permanently delete all mods in your Mods folder and reset to vanilla state.</source>
        <translation>您確定要刪除所有模組嗎？ &lt;br&gt;&lt;br&gt;警告：這將永久刪除 Mods 資料夾中的所有模組並重設為普通狀態。</translation>
    </message>
    <message>
        <source>Export current mod list to file?</source>
        <translation>導出目前模組列表到文件？</translation>
    </message>
    <message>
        <source>Failed to export mod list.</source>
        <translation>導出模組列表失敗</translation>
    </message>
    <message>
        <source>Import failed</source>
        <translation>導入失敗</translation>
    </message>
    <message>
        <source>{mods_config} does not exist, skipping mod import.</source>
        <translation>{mods_config} 不存在，略過模組導入。</translation>
    </message>
    <message>
        <source>Import Mod List</source>
        <translation>導入模組列表</translation>
    </message>
    <message>
        <source>Confirm Import</source>
        <translation>確認導入</translation>
    </message>
    <message>
        <source>Import mod list from file?</source>
        <translation>從文件導入模組列表？</translation>
    </message>
    <message>
        <source>This will overwrite your current mod list.</source>
        <translation>這將覆蓋你目前的模組列表。</translation>
    </message>
    <message>
        <source>Failed to import mod list</source>
        <translation>導入模組列表失敗</translation>
    </message>
    <message>
        <source>Cache Cleared</source>
        <translation>清除緩存</translation>
    </message>
    <message>
        <source>Cache Clear</source>
        <translation>清除緩存</translation>
    </message>
    <message>
        <source>Steam&apos;s downloading folder is already empty.</source>
        <translation>Steam 的下載資料夾已經是空的。</translation>
    </message>
    <message>
        <source>Cache Clear Failed</source>
        <translation>清除緩存失敗</translation>
    </message>
    <message>
        <source>Steam Action Failed</source>
        <translation>Steam 操作失敗</translation>
    </message>
    <message>
        <source>No Games Found</source>
        <translation>找不到遊戲</translation>
    </message>
    <message>
        <source>Confirm Library Repair</source>
        <translation>確認修復庫</translation>
    </message>
    <message>
        <source>Library Repair Started</source>
        <translation>庫修復已開始</translation>
    </message>
    <message>
        <source>Path not set, Please check your settings and Try again.</source>
        <translation>路徑未設置，請檢查你的設置並重試。</translation>
    </message>
    <message>
        <source>Process failed</source>
        <translation>處理失敗</translation>
    </message>
    <message>
        <source>Could not process: {item}</source>
        <translation>無法處理：{item}</translation>
    </message>
    <message>
        <source>Failed to process item: {item} due to the following error: {e}</source>
        <translation>處理項目失敗：{item} 由於以下錯誤：{e}</translation>
    </message>
    <message>
        <source>Steam user Check failed</source>
        <translation>Steam 用戶檢查失敗</translation>
    </message>
    <message>
        <source>You are not a Steam user, or Path not set, Please check settings and try again.</source>
        <translation>你不是 Steam 用戶，或者路徑未設置，請檢查設置並重試。</translation>
    </message>
    <message>
        <source>Error: {e}</source>
        <translation>錯誤：{e}</translation>
    </message>
</context>
<context>
    <name>TroubleshootingDialog</name>
    <message>
        <source>Game Files Recovery</source>
        <translation>遊戲文件恢復</translation>
    </message>
    <message>
        <source>If you&apos;re experiencing issues with your game, you can try the following recovery options. Steam will automatically redownload any deleted files on next launch.</source>
        <translation>如果你在遊戲中遇到問題，可以嘗試以下恢復選項，Steam 將在下次啟動時自動重新下載已刪除的文件。</translation>
    </message>
    <message>
        <source>Reset game files (Preserves local mods, deletes and redownloads game files)</source>
        <translation>重置遊戲文件（保留本地模組，刪除並重新下載遊戲文件）</translation>
    </message>
    <message>
        <source>Deletes and redownloads game files but keeps your local mods intact.</source>
        <translation>刪除並重新下載遊戲文件，但保留你的本地模組。</translation>
    </message>
    <message>
        <source>Reset Steam Workshop mods (Deletes and redownloads all Steam mods)</source>
        <translation>重置Steam工作坊模組（刪除並重新下載所有Steam模組）</translation>
    </message>
    <message>
        <source>Deletes all Steam Workshop mods and triggers redownload.</source>
        <translation>刪除所有Steam工作坊模組並重新下載。</translation>
    </message>
    <message>
        <source>Reset mod configurations (Preserves ModsConfig.xml and Prefs.xml)</source>
        <translation>重置模組配置（保留ModsConfig.xml和Prefs.xml）</translation>
    </message>
    <message>
        <source>Deletes mod configuration files except ModsConfig.xml and Prefs.xml.</source>
        <translation>刪除模組配置文件，但保留 ModsConfig.xml 和 Prefs.xml。</translation>
    </message>
    <message>
        <source>Reset game configurations (ModsConfig.xml, Prefs.xml, KeyPrefs.xml)*</source>
        <translation>重置遊戲配置（ModsConfig.xml, Prefs.xml, KeyPrefs.xml）</translation>
    </message>
    <message>
        <source>Deletes game configuration files including ModsConfig.xml, Prefs.xml, and KeyPrefs.xml.</source>
        <translation>刪除遊戲配置文件，包括 ModsConfig.xml、Prefs.xml 和 KeyPrefs.xml。</translation>
    </message>
    <message>
        <source>After resetting game configurations, launch the game directly through Steam to regenerate ModsConfig.xml, then restart RimSort.</source>
        <translation>重置遊戲配置後，請通過 Steam 直接啟動遊戲以重新生成 ModsConfig.xml，然後重新啟動 RimSort。</translation>
    </message>
    <message>
        <source>Apply Recovery</source>
        <translation>應用恢復選項</translation>
    </message>
    <message>
        <source>Cancel</source>
        <translation>取消</translation>
    </message>
    <message>
        <source>Mod Configuration Options</source>
        <translation>模組配置選項</translation>
    </message>
    <message>
        <source>Manage your mod configurations and load order. These options help you organize and share your mod setup.</source>
        <translation>管理你的模組配置和加載順序。這些選項可幫助你組織和分享模組設置。</translation>
    </message>
    <message>
        <source>Save your current mod list to a .xml file to share with others.</source>
        <translation>將目前的模組列表保存為 .xml 文件以便與他人分享。</translation>
    </message>
    <message>
        <source>Clean Orphaned Mods</source>
        <translation>清理孤立的模組</translation>
    </message>
    <message>
        <source>Remove stale workshop entries for mods no longer on disk</source>
        <translation>刪除磁碟上不再存在的模組的陳舊創意工坊條目</translation>
    </message>
    <message>
        <source>Export Mod List</source>
        <translation>導出模組列表</translation>
    </message>
    <message>
        <source>Export your current mod list to a file</source>
        <translation>將目前模組列表導出到文件</translation>
    </message>
    <message>
        <source>Import a mod list in .xml format from another player</source>
        <translation>從其他玩家導入 .xml 格式的模組列表</translation>
    </message>
    <message>
        <source>Import Mod List</source>
        <translation>導入模組列表</translation>
    </message>
    <message>
        <source>Import a mod list from a file</source>
        <translation>從文件導入模組列表</translation>
    </message>
    <message>
        <source>Delete all mods and reset to vanilla state</source>
        <translation>刪除所有模組並重置為原版狀態</translation>
    </message>
    <message>
        <source>Steam Utilities</source>
        <translation>Steam 工具</translation>
    </message>
    <message>
        <source>Delete Steam&apos;s downloading folder to fix download issues</source>
        <translation>刪除 Steam 下載資料夾以修復下載問題</translation>
    </message>
    <message>
        <source>Check and repair RimWorld game files</source>
        <translation>檢查並修復 RimWorld 遊戲文件</translation>
    </message>
    <message>
        <source>Verify integrity of all installed Steam games</source>
        <translation>驗證所有已安裝 Steam 遊戲的完整性</translation>
    </message>
    <message>
        <source>Warning: These operations will delete selected files permanently!</source>
        <translation>警告：這些操作將永久刪除所選文件！</translation>
    </message>
    <message>
        <source>Troubleshooting</source>
        <translation>故障排除</translation>
    </message>
    <message>
        <source>Export List</source>
        <translation>導出列表</translation>
    </message>
    <message>
        <source>Import List</source>
        <translation>導入列表</translation>
    </message>
    <message>
        <source>Reset to Vanilla</source>
        <translation>重置為原版</translation>
    </message>
    <message>
        <source>This will delete all mods in your Mods folder and reset to vanilla state</source>
        <translation>這將刪除你的模組資料夾中的所有模組並重置為原版狀態</translation>
    </message>
    <message>
        <source>Clear All Mods</source>
        <translation>清除所有模組</translation>
    </message>
    <message>
        <source>Steam-specific utilities to help resolve download and game file issues.</source>
        <translation>Steam 專用工具，幫助解決下載和遊戲文件問題。</translation>
    </message>
    <message>
        <source>Clear Download Cache</source>
        <translation>清理下載緩存</translation>
    </message>
    <message>
        <source>Verify Game Files</source>
        <translation>驗證遊戲文件</translation>
    </message>
    <message>
        <source>Repair Steam Library</source>
        <translation>修復 Steam 庫</translation>
    </message>
</context>
<context>
    <name>UpdateManager</name>
    <message>
        <source>RimSort update found</source>
        <translation>Rimsort更新發現</translation>
    </message>
    <message>
        <source>An update to RimSort has been released: {latest_tag_name}</source>
        <translation>對Rimsort的更新已發佈： {latest_tag_name}</translation>
    </message>
    <message>
        <source>Requests will be accepted again {when}.</source>
        <translation>請求將再次被接受{when}。</translation>
    </message>
    <message>
        <source>RimSort Update Error</source>
        <translation>RimSort 更新錯誤</translation>
    </message>
    <message>
        <source>GitHub&apos;s API rate limit has been reached</source>
        <translation>GitHub 的 API 速率已達到限制</translation>
    </message>
    <message>
        <source>Too many requests were sent from your network, so GitHub declined this update check. Nothing is wrong with your installation.&lt;br&gt;&lt;br&gt;{reset}&lt;br&gt;&lt;br&gt;Adding a GitHub personal access token under Settings - Advanced raises the limit substantially and usually removes this.</source>
        <translation>從您的網路發送了太多請求，因此 GitHub 拒絕了此更新檢查。您的安裝沒有任何問題。 &lt;br&gt;&lt;br&gt;&lt;br&gt;&lt;br&gt;在「設定 - 進階」下新增 GitHub 個人存取權杖會大幅提高限制，通常會刪除此限制。 {reset}</translation>
    </message>
    <message>
        <source>Downloading RimSort {tag_name} release...</source>
        <translation>下載Rimsort {tag_name}版本...</translation>
    </message>
    <message>
        <source>Creating backup... (this may take several minutes)</source>
        <translation>正在創建備份...（這可能需要幾分鐘）</translation>
    </message>
    <message>
        <source>Update downloaded</source>
        <translation>更新下載</translation>
    </message>
    <message>
        <source>You are running RimSort {current_version}&lt;br&gt;Do you want to update now?</source>
        <translation>您正在執行 RimSort {current_version}&lt;br&gt;您想立即更新嗎？</translation>
    </message>
    <message>
        <source>Do you want to proceed with the update?</source>
        <translation>您想繼續更新嗎？</translation>
    </message>
    <message>
        <source>&lt;br&gt;Successfully retrieved latest release.&lt;br&gt;The update will be installed from: {update_source_path}</source>
        <translation>&lt;br&gt;已成功檢索最新版本。 &lt;br&gt;將從下列位置安裝更新：{update_source_path}</translation>
    </message>
    <message>
        <source>Checking for RimSort updates...</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Creating Backup</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Backup timed out. Waiting for the backup to stop...</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Backup timed out. The update was stopped.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to create a backup before updating. Do you want to continue without a backup?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Backing up files: {current} / {total}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No compatible update download was found. Your installation has not been changed.&lt;br&gt;&lt;br&gt;Check &lt;a href=&quot;https://github.com/RimSort/RimSort/releases&quot;&gt;RimSort releases&lt;/a&gt; for a download matching your operating system and CPU architecture.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>&lt;br&gt;&lt;br&gt;AppImage installations require a compatible AppImage download.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort could not read its current version, so it cannot safely check for updates.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Download a stable release manually from &lt;a href=&quot;https://github.com/RimSort/RimSort/releases/latest&quot;&gt;the RimSort releases page&lt;/a&gt;.</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>UseThisInsteadPanel</name>
    <message>
        <source>RimSort - Replacements found for Workshop mods</source>
        <translation>RimSort - 已找到工作坊模組的替代項</translation>
    </message>
    <message>
        <source>There are replacements available for Workshop mods!</source>
        <translation>已有可替代的模組可用於工作坊模組！</translation>
    </message>
    <message>
        <source>The following table displays Workshop mods with suggested replacements according to the &quot;Use This Instead&quot; database, grouped by replacement mod.</source>
        <translation>下表顯示了根據“使用此替代”數據庫提供的建議替換的創意工坊模組，並按替換模組分組。</translation>
    </message>
    <message>
        <source>Do nothing and exit</source>
        <translation>不執行任何操作並退出</translation>
    </message>
    <message>
        <source>Select</source>
        <translation>選擇</translation>
    </message>
    <message>
        <source>Select all Originals</source>
        <translation>選擇所有原件</translation>
    </message>
    <message>
        <source>Select all Replacements</source>
        <translation>選擇所有替換件</translation>
    </message>
    <message>
        <source>Delete Selected Mods</source>
        <translation>刪除選定的模組</translation>
    </message>
    <message>
        <source>Installed</source>
        <translation>已安裝</translation>
    </message>
    <message>
        <source>Not Installed</source>
        <translation>未安裝</translation>
    </message>
    <message>
        <source>Group {0}</source>
        <translation>組{0}</translation>
    </message>
    <message>
        <source>Original</source>
        <translation>原來的</translation>
    </message>
    <message>
        <source>Replacement [{0}]</source>
        <translation>替換[{0}]</translation>
    </message>
</context>
<context>
    <name>WorkshopModUpdaterPanel</name>
    <message>
        <source>RimSort - Updates found for Workshop mods</source>
        <translation>RimSort - 找到創意工坊模組的更新</translation>
    </message>
    <message>
        <source>There are updates available for Workshop mods!</source>
        <translation>創意工坊模組有更新！</translation>
    </message>
    <message>
        <source>Update Mods with SteamCMD</source>
        <translation>使用 SteamCMD 更新模組</translation>
    </message>
    <message>
        <source>Update Mods with Steam</source>
        <translation>使用 Steam 更新模組</translation>
    </message>
    <message>
        <source>Delete Selected Mods</source>
        <translation>刪除選定的模組</translation>
    </message>
    <message>
        <source>
The following table displays Workshop mods available for update from Steam.</source>
        <translation>下表顯示了可從 Steam 更新的創意工坊模組。</translation>
    </message>
</context>
<context>
    <name>_UploadLogDialog</name>
    <message>
        <source>Uploading Log...</source>
        <translation>上傳日誌...</translation>
    </message>
    <message>
        <source>Log Upload Successful</source>
        <translation>日誌上傳成功</translation>
    </message>
    <message>
        <source>Log file uploaded successfully! Copied URL to clipboard.</source>
        <translation>日誌文件上傳成功！已將鏈接複製到剪貼簿。</translation>
    </message>
    <message>
        <source>Log Upload Failed</source>
        <translation>日誌上傳失敗</translation>
    </message>
    <message>
        <source>Log file upload failed!</source>
        <translation>日誌文件上傳失敗！</translation>
    </message>
    <message>
        <source>Please check your internet connection and try again.</source>
        <translation>請檢查你的互聯網連接並重試。</translation>
    </message>
</context>
<context>
    <name>check_if_pfids_blacklisted</name>
    <message>
        <source>Download blacklisted mods</source>
        <translation>下載黑名單模組</translation>
    </message>
    <message>
        <source>Skip blacklisted mods</source>
        <translation>略過黑名單模組</translation>
    </message>
</context>
<context>
    <name>copy_to_clipboard_safely</name>
    <message>
        <source>Failed to copy to clipboard.</source>
        <translation>複製到剪貼簿失敗。</translation>
    </message>
    <message>
        <source>RimSort failed to copy the text to your clipboard. Please copy it manually.</source>
        <translation>RimSort 無法將文本複製到你的剪貼簿。請手動複製。</translation>
    </message>
</context>
<context>
    <name>dialog</name>
    <message>
        <source>Invalid Game Location</source>
        <translation>遊戲地點無效</translation>
    </message>
    <message>
        <source>Invalid Config Folder</source>
        <translation>無效的設定檔夾</translation>
    </message>
    <message>
        <source>Invalid Local Mods Folder</source>
        <translation>無效的本地 Mod 資料夾</translation>
    </message>
</context>
<context>
    <name>find_circular_dependencies</name>
    <message>
        <source>Unable to Sort</source>
        <translation>無法排序</translation>
    </message>
    <message>
        <source>RimSort found circular dependencies in your mods list. Please see the details for dependency loops.</source>
        <translation>RimSort 在你的模組列表中發現了循環依賴。請查看詳細資訊以瞭解循環依賴。</translation>
    </message>
</context>
<context>
    <name>launch_game_process</name>
    <message>
        <source>Game launch failed</source>
        <translation>遊戲啟動失敗</translation>
    </message>
    <message>
        <source>Unable to launch RimWorld</source>
        <translation>無法啟動 RimWorld</translation>
    </message>
    <message>
        <source>RimSort could not start RimWorld as the game folder is empty or invalid: [{game_install_path}] Please check that the game folder is properly set and that the RimWorld executable exists in it.</source>
        <translation>RimSort 無法啟動 RimWorld 因為遊戲資料夾為空或無效：[{game_install_path}] 請檢查遊戲資料夾是否正確設置，並且 RimWorld 可執行文件是否存在。</translation>
    </message>
    <message>
        <source>Invalid game folder</source>
        <translation>遊戲文件夾無效</translation>
    </message>
    <message>
        <source>RimSort could not validate the RimWorld executable in the specified folder: {game_install_path}. Please check that this directory is correct and contains a valid RimWorld game executable.</source>
        <translation>RimSort 無法驗證指定文件夾中的 RimWorld 可執行文件：{game_install_path}。請檢查該目錄是否正確並包含有效的 RimWorld 遊戲可執行文件。</translation>
    </message>
</context>
<context>
    <name>panel</name>
    <message>
        <source>Export Success</source>
        <translation>導出成功</translation>
    </message>
    <message>
        <source>Successfully exported {count} items to {file_path}</source>
        <translation>已成功將 {count} 個項目導出到 {file_path}</translation>
    </message>
</context>
<context>
    <name>platform_specific_open</name>
    <message>
        <source>Path not found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The selected path does not exist.</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>rmtree</name>
    <message>
        <source>RimSort tried to remove a directory that does not exist.</source>
        <translation>RimSort 嘗試刪除一個不存在的目錄。</translation>
    </message>
    <message>
        <source>Directory does not exist: {path}</source>
        <translation>目錄不存在：{path}</translation>
    </message>
    <message>
        <source>Failed to remove directory</source>
        <translation>無法刪除目錄</translation>
    </message>
    <message>
        <source>RimSort tried to remove a directory that is not a directory.</source>
        <translation>RimSort 嘗試刪除一個不是目錄的目錄。</translation>
    </message>
    <message>
        <source>Path is not a directory: {path}</source>
        <translation>路徑不是目錄：{path}</translation>
    </message>
    <message>
        <source>An OSError occurred while trying to remove a directory.</source>
        <translation>在嘗試刪除目錄時發生 OSError。</translation>
    </message>
    <message>
        <source>{e.strerror} occurred at {e.filename} with error code {error_code}.</source>
        <translation>{e.strerror} 在 {e.filename} 發生，錯誤代碼 {error_code}。</translation>
    </message>
</context>
<context>
    <name>self.dialog</name>
    <message>
        <source>Clear all locations</source>
        <translation>清除所有地點</translation>
    </message>
    <message>
        <source>Are you sure you want to clear all locations?</source>
        <translation>您確定要清除所有位置嗎？</translation>
    </message>
</context>
<context>
    <name>validate_rimworld_mods_list</name>
    <message>
        <source>Unable to read data</source>
        <translation>無法讀取數據</translation>
    </message>
    <message>
        <source>RimSort was unable to read the supplied mods list.</source>
        <translation>RimSort 無法讀取提供的模組列表。</translation>
    </message>
    <message>
        <source>The supplied mods list may be missing or invalid. If you just (re)installed RimWorld, you may need to run it once to generate the mods list.</source>
        <translation>提供的模組列表可能缺失或無效。如果你剛剛（重新）安裝了 RimWorld，你可能需要運行一次以生成模組列表。</translation>
    </message>
    <message>
        <source>RimSort was unable to read the supplied mods list because it may be invalid or missing.</source>
        <translation>RimSort 無法讀取提供的模組列表，因為它可能無效或缺失。</translation>
    </message>
</context>
</TS>
