<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE TS>
<TS version="2.1" language="en_US">
<context>
    <name>AcfLogReader</name>
    <message>
        <source>Delete Selected Mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Import ACF Data</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Export ACF Data</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Export to CSV</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Search:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>All Searchable Columns</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Searches selected column or all searchable columns if set to &apos;All&apos;</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>BaseModsPanel</name>
    <message>
        <source>Deselect all</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Select all</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Do nothing and exit</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Name</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Author</source>
        <translation type="unfinished">Author</translation>
    </message>
    <message>
        <source>Package ID</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Published File Id</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Supported Versions</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Mod Downloaded</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Updated on Workshop</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Source</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Path</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Workshop Page</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Open Page</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Refresh</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>SteamCMD</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Download with SteamCMD</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Select</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Steam</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Subscribe selected</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Unsubscribe selected</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Delete</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>CollectionImport</name>
    <message>
        <source>Add Workshop collection link</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Invalid Link</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Invalid Workshop collection link. Please enter a valid Workshop collection link.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Incomplete import</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{count} mods could not be imported due to missing package ids. This may happen if you don&apos;t have all the mods downloaded.&lt;br&gt;&lt;br&gt;Try subscribing to the collection first</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>DatabaseBuilder</name>
    <message>
        <source>No PublishedFileIDs</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>DB Builder query did not return any PublishedFileIDs!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>This is typically caused by invalid/missing Steam WebAPI key, or a connectivity issue to the Steam WebAPI.&lt;br&gt;PublishedFileIDs are needed to retrieve mods from Steam!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Are you sure?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Here be dragons.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>WARNING: It is NOT recommended to subscribe to this many mods at once via Steam. Steam has limitations in place seemingly intentionally and unintentionally for API subscriptions. It is highly recommended that you instead download these mods to a SteamCMD prefix by using SteamCMD. This can take longer due to rate limits, but you can also re-use the script generated by RimSort with a separate, authenticated instance of SteamCMD, if you do not want to anonymously download via RimSort.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Steam DB Builder</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>This operation will compare 2 databases, A &amp; B, by checking dependencies from A with dependencies from B.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>- This will produce an accurate comparison of dependency data between 2 Steam DBs.&lt;br&gt;A report of discrepancies is generated. You will be prompted for these paths in order:&lt;br&gt;&lt;br&gt;	1) Select input A&lt;br&gt;	2) Select input B</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>- This will effectively recursively overwrite A&apos;s key/value with B&apos;s key/value to the resultant database.&lt;br&gt;- Exceptions will not be recursively updated. Instead, they will be overwritten with B&apos;s key entirely.&lt;br&gt;- The following exceptions will be made:&lt;br&gt;&lt;br&gt;	{DB_BUILDER_RECURSE_EXCEPTIONS}&lt;br&gt;&lt;br&gt;The resultant database, C, is saved to a user-specified path. You will be prompted for these paths in order:&lt;br&gt;&lt;br&gt;	1) Select input A (db to-be-updated)&lt;br&gt;	2) Select input B (update source)&lt;br&gt;	3) Select output C (resultant db)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Steam DB comparison report: {count} found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Click &apos;Show Details&apos; to see the full report!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>This operation will merge 2 databases, A &amp; B, by recursively updating A with B, barring exceptions.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Save Error</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to save merged database</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Error: {e}</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>DownloadRimWorldDialog</name>
    <message>
        <source>Download RimWorld Version</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Version:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Browse</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Destination:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Steam Username</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Steam Username:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Download</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Note: An interactive console will open. You will be prompted to enter your password and Steam Guard code if required.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Select Destination Folder</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Error</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Please select a version.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Please select a destination folder.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Please enter your Steam username.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Could not determine depot IDs for this platform.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>SteamCMD is not set up. Please set it up in the settings first.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Download Started</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>SteamCMD has been launched in a new terminal window.
Please follow the prompts to complete the download.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to start download: {e}</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>DuplicateModsPanel</name>
    <message>
        <source>RimSort - Duplicate Mods Found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Duplicate mods detected!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>
The following table displays duplicate mods grouped by package ID. Select which versions to keep and choose an action.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Delete Selected Mods</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>FatalErrorDialog</name>
    <message>
        <source>Show Details</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Close</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Open Log Directory</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Upload Log</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Upload log to RimSort Logs</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Hide Details</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>FileSearchController</name>
    <message>
        <source>Preparing search...</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Starting new search...</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Active Mods Error</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No active mods found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Inactive Mods Error</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No inactive mods found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Stopping search...</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Search stopped by user</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Regular Expression Error</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>There was an error with your regular expression pattern.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{error_msg}&lt;br&gt;&lt;br&gt;Try simplifying your pattern or check for syntax errors.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{error_msg}&lt;br&gt;&lt;br&gt;Try running RimSort with administrator privileges or check folder permissions.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{error_msg}&lt;br&gt;&lt;br&gt;Try searching in smaller batches or use the &apos;streaming search&apos; method for very large files.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{error_msg}&lt;br&gt;&lt;br&gt;Please check your settings and try again.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>File Access Error</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort doesn&apos;t have permission to access some files.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Memory Error</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort ran out of memory while searching.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Search Error</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>An error occurred during the search.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Search failed: {error_msg}...</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Filter: {visible_rows} of {rowCount} results visible</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Location Not Set</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No valid search location is available for the selected scope. Please configure your game folders in the settings.</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>FileSearchDialog</name>
    <message>
        <source>Search for:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Enter text to search for in files</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Recent Searches</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Search in:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>active mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>inactive mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>all mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>configs folder</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Search Options:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Case sensitive</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Match exact case when searching</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Use regex (pattern search)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Enable to use regular expressions in search
Examples:
- &apos;def.*\(&apos; to find function definitions
- &apos;&lt;[^&gt;]+&gt;&apos; to find XML tags
- &apos;\d+\.\d+(\.\d+)?&apos; to find version numbers</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>XML files only</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>When checked, search only XML files and use optimized XML search.
When unchecked, search all file types with standard search.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Exclude from Search:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Skip translations</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Skip translation files to improve search speed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Skip .git folder</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Skip Git repository folders</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Skip Source folder</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Skip Source folders containing C# code</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Skip Textures folder</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Skip Textures folders containing images</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Search method is automatically selected based on options</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Search</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Stop</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Ready to search</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Filter results:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Filter results by mod name, file name, or path</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Search Results:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Mod Name</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>File Name</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Path</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Preview</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Found {result_count} results</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No results found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Open File (Enter)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Open Containing Folder (Ctrl+O)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Copy Path (Ctrl+C)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Open With...</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Notepad</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>VS Code</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Default Editor</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Clear Recent Searches</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Filter: {visible_rows} of {total_rows} results visible</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Found {total_rows} results</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Right-click a result for actions</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>File Search</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Right-click for actions</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>FilterPanel</name>
    <message>
        <source>Mod Source</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Mod Type</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Tags</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Select All</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>None</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Clear All</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>GitHubModsPanel</name>
    <message>
        <source>RimSort - GitHub Mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>GitHub Mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>
Manage mods installed from GitHub releases.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Check for Updates</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Update Selected</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Uninstall</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Delete mod completely</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Convert to plain git mod</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Delete mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Delete the following mods completely? This cannot be undone.

{mod_list}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Deleted {n} mod(s).</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>File deletion failed for: {names}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Convert the following mods to git tracking? They will be updated via the Git Mod Updater instead of GitHub releases.

{mod_list}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Release-based mods will be re-cloned from HEAD, replacing current files.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Convert to git tracking</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Converted {n} mod(s) to git tracking.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed: {names}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Checking for updates...</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{count} update(s) available: {names}{suffix}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>All mods are up to date.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Update check failed: {error}</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>IgnoreJsonEditor</name>
    <message>
        <source>RimSort - Manage Ignore List</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Mods checked below will be removed from the ignore list.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Remove Selected</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Save</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Cancel</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Error</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to load ignored mods: {e}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Success</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Ignore list has been saved successfully.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to save changes to ignore list.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Error saving changes: {e}</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>InstanceController</name>
    <message>
        <source>Invalid archive path</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The provided archive path is invalid.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Please provide a valid archive path.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Error restoring instance</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>An error occurred while reading instance archive: {e}</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>InstanceService</name>
    <message>
        <source>Essential path(s)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Essential path(s) are invalid or not set!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort requires the below paths to be set.&lt;br/&gt;&lt;br/&gt;1) Game folder (Folder where RimWorld is installed).&lt;br/&gt;&lt;br/&gt;2) Config folder (Folder where ModsConfig.xml is located)&lt;br/&gt;&lt;br/&gt;3) Local mods folder (Mods folder inside the RimWorld installation).&lt;br/&gt;&lt;br/&gt;4) Steam mods folder (Only set if you use Steam user also enable Steam Client Integration)&lt;br/&gt;&lt;br/&gt;Try Using the autodetect functionality to set all paths automatically.&lt;br/&gt;&lt;br/&gt;Would you like to open the settings to configure them now?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Yes</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Provide instance name</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Input a unique name for the backed up instance that is not &quot;{name}&quot;</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Compressing [{instance_name}] instance folder to archive...</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Error compressing instance</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>An error occurred while compressing instance folder: {e}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Please check the logs for more information.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Error restoring instance</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Archive not found at path: {input_path}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>An error occurred while reading instance archive: {e}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Instance folder exists</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Instance folder already exists: {instance_folder_path}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Do you want to continue and replace the existing instance folder?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Replace</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Restoring instance [{name}] from archive...</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Invalid instance folder paths</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Some folder paths from the restored instance are invalid and were cleared. Please reconfigure them in the settings</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Invalid paths: {path}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Couldn&apos;t restore steamcmd symlink/junction</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The steamcmd symlink/junction could not be restored as the local folder is not set or invalid. The symlink/junction will need to be manually recreated.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>An error occurred while restoring instance [{name}].</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The instance folder was not found after extracting the archive. Perhaps the archive is corrupt or the instance name is invalid.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Create new instance</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Input a unique name of new instance that is not already used:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Game content not found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Cannot clone this instance until its game content location is resolved.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Clone instance [{name}]</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>What would you like to do with the configured Workshop mods folder?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Workshop folder: {folder}&lt;br&gt;&lt;br&gt;Option 1: Convert to SteamCMD&lt;br&gt;RimSort will copy all Workshop mods to the new instance&apos;s local mods folder, converting them to SteamCMD mods that you can manage inside the new instance. The Workshop folder will be ignored for this instance to prevent duplicate mods.&lt;br&gt;&lt;br&gt;Option 2: Keep Workshop Folder&lt;br&gt;The new instance will use the same Workshop folder as the original instance. You can change this later in the settings if needed.&lt;br&gt;&lt;br&gt;How would you like to proceed?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Convert to SteamCMD</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Keep Workshop Folder</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Cancelled</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Workshop mods not found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Workshop mods folder at [{existing_instance_workshop_folder}] not found.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Error cloning instance</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Unable to clone instance.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Please enter a valid, unique instance name. It cannot be &apos;{name}&apos; or empty.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Create new instance [{instance_name}]</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Would you like to automatically generate run args for the new instance?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>This will try to generate run args for the new instance based on the configured Game/Config folders.&lt;br&gt;&lt;br&gt;Generated run arguments preview:&lt;br&gt;{preview}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Error creating instance</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Unable to create new instance.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Problem deleting instance</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Unable to delete instance {current_instance}.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The default instance cannot be deleted.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Error deleting instance</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The selected instance does not exist.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Delete instance {current_instance}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Are you sure you want to delete the selected instance and all of its data?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>This action cannot be undone.</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>LanguageController</name>
    <message>
        <source>Language Changed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The language has been updated.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Restart the application to apply the change. Restart now?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Restart</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>MainContent</name>
    <message>
        <source>Essential path(s)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Scanning mod sources and populating metadata...</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Metadata not loaded</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Mod metadata has not finished loading. Please wait and try again.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Sorting algorithm not implemented</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The selected sorting algorithm is not implemented</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Import failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Could not read the selected mod list file.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to export to file</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to export active mods to file:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Important</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Steam client integration not set up</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Steam client integration is not set up. Please set it up to download mods using Steam</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Download Rentry Mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Please select a download method.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Select which method you want to use to download missing Rentry mods.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Export active mod list</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Copied active mod list report to clipboard...</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Click &quot;Show Details&quot; to see the full report!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Report too long</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Even the first mod exceeds the 200,000 character limit.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Cannot upload this report to Rentry.co.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The mod list report exceeds 200,000 characters.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Rentry.co may reject uploads that are too long. Would you like to truncate the report to the first {max_mods} mods or cancel the upload?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Truncate to the first {max_mods} mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Uploaded active mod list</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Uploaded active mod list report to Rentry.co! The URL has been copied to your clipboard:&lt;br&gt;&lt;br&gt;{url}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to upload</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to upload exported active mod list to Rentry.co</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Could not open directory</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{directory_name} path does not exist or is not set.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Would you like to set the path now?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Open settings</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>File not found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The file you are trying to upload does not exist.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>File: {path}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Upload failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to upload log file to RimSort Logs.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Uploaded file</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to upload file.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Game or config location is not set</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Configure game and config locations before saving a mod list.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Configured game location: {path}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Checked content locations: {paths}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Discovered Data location: {path}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Not found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Missing official modules: {package_ids}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The existing ModsConfig.xml could not be read or validated.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Incomplete game content discovery</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort could not verify all official game content. Saving this list may remove Core or enabled DLC from ModsConfig.xml. Check the game content paths before continuing.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Save anyway</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Could not save active mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to save active mods to file:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Confirm texture deletion</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>This will delete all optimized .dds textures from your active mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Are you sure you want to delete all .dds textures? You can re-optimize them later if needed.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Delete textures</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No valid paths for todds</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>todds could not find any valid mod folders to process.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Confirm ACF import</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>This will replace your current steamcmd .acf file</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Are you sure you want to import .acf? This only works for steamcmd</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Import .acf</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Export Error</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>ACF file not found at: {acf_path}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Export Success</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Successfully exported ACF to {file_path}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Export failed: Permission denied - check file permissions</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Export failed: {e}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Checking Steam Workshop mods for updates...</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to check for Workshop updates</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No Workshop mods to check for updates</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Unable to check for updates</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>All Workshop mods appear to be up to date!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Steam Client Integration is disabled</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort - SteamCMD setup</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Unable to create SteamCMD runner!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>There is an active process already running!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Unable to initiate SteamCMD installation. Local mods path not set!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Please configure local mods path in Settings before attempting to install.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No PublishedFileIds were supplied in operation.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Please add mods to list before attempting to download.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort - SteamCMD downloader</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>SteamCMD not found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>SteamCMD executable was not found.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Please setup an existing SteamCMD prefix, or setup a new prefix with &quot;Setup SteamCMD&quot;.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Processing Steam subscription action(s) via Steamworks API...</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Download or select from local</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Please select a ZIP file to add to the local mods directory.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>You can download a ZIP file from the internet, or select a file from your local machine.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Enter zip file url</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Enter a zip file url (http/https) to download to local mods:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to download zip file</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The zip file could not be downloaded.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The selected file does not exist.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>File: {file_path}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Unsupported Compression Method</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>This ZIP file uses a compression method that is not supported by this version.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to extract zip file</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The zip file could not be extracted.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Existing files or directories found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>All files in the archive already exist in the target path.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The following files or directories already exist in the target path:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Extraction completed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The ZIP file was successfully extracted!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Extraction failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>An error occurred during extraction.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Git integration will not work without Git installed! Do you want to open download page for Git?&lt;br&gt;&lt;br&gt;If you just installed Git, please restart RimSort for the PATH changes to take effect.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>This operation will overwrite the {rules_source} database located at the following path:&lt;br&gt;&lt;br&gt;{path}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Invalid game folder</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimWorld executable was not found in the configured game location.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Game content not found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The game executable is valid, but RimSort could not locate its content. The game may not find its Data or Mods folders. Check the game content paths before continuing.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Run anyway</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>todds Optimization Failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>todds texture optimization failed (exit code: {exit_code}), but the game will launch anyway.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Steam protocol launch requires Steam Client Integration to be enabled.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Please enable Steam Client Integration in Settings → Steam to use this feature.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Please configure &quot;Use This Instead&quot; database in settings.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No suggestions were found in the &quot;Use This Instead&quot; database.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>git not found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Essential path(s) are invalid or not set!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort requires the below paths to be set.&lt;br/&gt;&lt;br/&gt;1) Game folder (Folder where RimWorld is installed).&lt;br/&gt;&lt;br/&gt;2) Config folder (Folder where ModsConfig.xml is located)&lt;br/&gt;&lt;br/&gt;3) Local mods folder (Mods folder inside the RimWorld installation).&lt;br/&gt;&lt;br/&gt;4) Steam mods folder (Only set if you use Steam user also enable Steam Client Integration)&lt;br/&gt;&lt;br/&gt;Try Using the autodetect functionality to set all paths automatically.&lt;br/&gt;&lt;br/&gt;Would you like to open the settings to configure them now?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>This may be caused by malformed settings or improper migration between versions or different mod manager.&lt;br&gt;&lt;br&gt;Try resetting your settings, selecting a different sorting algorithm, or deleting your settings file.&lt;br&gt;&lt;br&gt;If the issue persists, please report it to the developers.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>You will need to redo Rentry import again after downloads complete.&lt;br&gt;&lt;br&gt;If there missing mods after download completes, they will be shown inside the missing mods panel.&lt;br&gt;&lt;br&gt;If RimSort is still not able to download some mods, It&apos;s due to the mod data not being available in both Rentry link and steam database.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Uploading {path_name} to RimSort Logs...</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Uploaded {path_name} to RimSort Logs</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The URL has been copied to your clipboard:&lt;br&gt;&lt;br&gt;{ret}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to upload to RimSort Logs</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>None of the configured mod folder paths exist on disk.&lt;br&gt;&lt;br&gt;Please verify your Local Mods and Workshop folders are correctly set in Settings, then try again.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort was unable to check your Workshop mods for updates.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Update check partially completed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{failed} out of {total} Workshop mods could not be checked for updates.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>This feature requires Steam Client Integration to be enabled in Settings.&lt;br&gt;&lt;br&gt;Please enable Steam Client Integration if you own the game on Steam.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>File: {file_path}&lt;br&gt;Error: {e}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>How would you like to proceed?&lt;br&gt;&lt;br&gt;1) Overwrite All — Replace all existing files and directories.&lt;br&gt;2) Cancel — Abort the operation.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{conflicts_list}&lt;br&gt;&lt;br&gt;How would you like to proceed?&lt;br&gt;&lt;br&gt;1) Overwrite All — Replace all existing files and directories.&lt;br&gt;2) Skip Existing — Extract only new files and leave existing ones untouched.&lt;br&gt;3) Cancel — Abort the extraction.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>git executable was not found in $PATH!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Edit Steam DB repo</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Enter URL (https://github.com/AccountName/RepositoryName):</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Edit Community Rules DB repo</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Edit Steam WebAPI key</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Enter your personal 32 character Steam WebAPI key here:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to read existing database</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to read the existing database!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Path: {path}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort - DB Builder</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Do you want to continue?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Edit SteamDB expiry:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Enter your preferred expiry duration in seconds (default 1 week/604800 sec):</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Tried configuring Dynamic Query with a value that is not an integer.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Please reconfigure the expiry value with an integer in terms of the seconds from epoch you would like your query to expire.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>You may experience longer loading times or higher memory usage.&lt;br&gt;&lt;br&gt;Check the todds output window for details.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Use This Instead</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Unsaved Changes</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>You have unsaved changes. What would you like to do?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Save and Run</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Run Anyway</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Import from RimWorld Save File</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimWorld save (*.rws);;All files (*.*)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Reset SteamCMD ACF data file</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Are you sure you want to reset SteamCMD ACF data file?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>This file is created and used by steamcmd to track mod informaton, This action cannot be undone.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Successfully deleted SteamCMD ACF data file: {steamcmd_appworkshop_acf_path}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>ACF data file will be recreated when you download mods using steamcmd next time.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>SteamCMD ACF data file does not exist</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>ACf file does not exist. It will be created when you download mods using steamcmd.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to open file.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to open the file with default text editor. It may not exist.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Recent RimSort settings changes may be lost when you close the app. Try &lt;b&gt;Save&lt;/b&gt; again before quitting if you want to keep them.</source>
        <translation>Recent RimSort settings changes may be lost when you close the app. Try &lt;b&gt;Save&lt;/b&gt; again before quitting if you want to keep them.</translation>
    </message>
    <message>
        <source>This save may be missing from Mod List History. Try &lt;b&gt;Save&lt;/b&gt; again if you want to record it.</source>
        <translation>This save may be missing from Mod List History. Try &lt;b&gt;Save&lt;/b&gt; again if you want to record it.</translation>
    </message>
    <message>
        <source>Click &lt;b&gt;OK&lt;/b&gt; to continue launching RimWorld.</source>
        <translation>Click &lt;b&gt;OK&lt;/b&gt; to continue launching RimWorld.</translation>
    </message>
    <message>
        <source>Mod list saved with warnings</source>
        <translation>Mod list saved with warnings</translation>
    </message>
    <message>
        <source>Your RimWorld mod list was saved.</source>
        <translation>Your RimWorld mod list was saved.</translation>
    </message>
</context>
<context>
    <name>MainContentController</name>
    <message>
        <source>GitHub Mod Updates Available</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{count} GitHub mod(s) have updates available.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Use Download → GitHub Mods to view and install updates.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Updated: {mods}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed: {mods}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>GitHub Auto-Update Complete</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No Git Mods Found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No git-based mods were found in your local mods folder.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No Repositories</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No repositories provided for update check.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Please select at least one repository to check.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Invalid git repository</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Could not find a valid git repository.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Errors during update check</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Some repositories encountered errors.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No updates found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>All repositories are up to date.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No new commits were found on remote branches.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Git Updates Found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{len} repositories have updates available.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Would you like to update them now?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Update All</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Cancel</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Updates Completed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>All repositories updated successfully!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to update repo!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>All pull operations failed.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{count} repositories could not be updated.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Partial Updates Completed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Some repositories updated successfully.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{success} succeeded, {failed} failed out of {total}.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No repositories provided for push operation.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Please select at least one repository to push.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Push Options</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Push changes to remote repositories?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>This will push local commits to the remote repositories.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Push</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Force Push</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Use force push?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Force push will overwrite remote history. Use with caution!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Normal Push</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Push Completed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>All repositories pushed successfully!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{count} repositories were pushed.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Push Failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>All push operations failed.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{count} repositories could not be pushed.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Successful pushes:
</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Partial Push Completed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Some repositories pushed successfully.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Clone Repository</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Do you want to clone this repository?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Clone</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Existing repository found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>An existing local repo that matches this repository was found:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{repo_folder}&lt;br/&gt;How would you like to handle? Choose option:&lt;br/&gt;&lt;br/&gt;1) Clone new repository (deletes existing and replaces)&lt;br/&gt;2) Update existing repository (in-place force-update)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Clone new</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Update existing</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Download failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to download database(s): {names}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Please check your internet connection and the configured URL.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Download complete</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Database(s) downloaded successfully: {names}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Already up to date</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Database(s) are already up to date: {names}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Repo retrieved</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The configured repository was cloned!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Cloned to: {path}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to clone repo!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Enter git repo</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Enter a git repository url (http/https) to clone to local mods:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>GitHub Rate Limit</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>This repository is hosted on GitHub. You can install it as a GitHub Mod to track releases and manage versions, or clone it directly as a standard git mod.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No releases found for this repository. You can install it as a GitHub Mod tracking the latest commit (you&apos;ll be notified if releases are published in the future), or clone it directly as a standard git mod.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>GitHub Repository Detected</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Repository: {owner_repo}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Install as GitHub Mod</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Clone as Git Mod</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Select Version</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Choose a version to install:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Select Asset</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Multiple release assets found. Choose one:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No Release ZIP Found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Release {tag} has no ZIP assets. Install from HEAD (latest commit) instead?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The release only contains source archives, which may not work as a RimWorld mod.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Existing mod found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>A mod folder already exists at this location: {path}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Replace it with the GitHub mod?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>GitHub Install Failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to install GitHub mod: {error}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>GitHub Mod Installed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Successfully installed {owner_repo} ({version})</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Release {tag} has no ZIP assets. Switch to HEAD instead?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Version Switch Failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to switch version: {error}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Version Switched</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Switched {owner_repo} to {version}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Invalid repository</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Repository URL is empty or invalid.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Please configure a valid repository URL in settings.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>An invalid repository was detected!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Invalid repository URL</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to parse repository information from URL.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>GitHub credentials missing</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>GitHub username and token are required for database upload.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Please configure your GitHub credentials in settings.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Repository not found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Local repository does not exist.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Would you like to clone the repository first?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>File does not exist</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Please ensure the file exists and then try to upload again!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Invalid database</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Database file does not contain version or timestamp.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>File: {file_path}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Database parse error</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to read or parse database file.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>GitHub API error</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to connect to GitHub API.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Fork created</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Created fork of repository.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Fork creation failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to create fork of repository.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Fork error</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Could not access or create fork repository.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Git repository error</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Invalid git repository.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Stash failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to stash uncommitted changes before pull.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Pull conflict</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Merge conflicts encountered during pull operation.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Please manually resolve conflicts and try again.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Pull failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to pull latest changes from remote.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Conflicts Auto-Resolved</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Merge conflicts were detected and automatically resolved.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Your local changes conflicted with remote changes. The repository has been reset to a clean state with the latest remote changes. Your original changes are preserved in the database file and will be committed.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Stash restore warning</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to restore stashed changes, but no conflicts detected.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Continuing with current state. Your database changes should still be present.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Branch creation failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to create new branch for upload.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Force push failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to force push changes to fork.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Force push error</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Error occurred while force pushing to remote.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Push failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to push changes to fork.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No changes</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No changes detected in database file.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The database appears to be up to date with the remote repository.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Commit failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to stage and commit changes.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Git operation error</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to perform git operations.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Pull request created</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Successfully created pull request!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Pull request failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to create pull request.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Upload Steam Workshop Database</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Are you sure you want to upload the Steam Workshop database to GitHub?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>This will create a pull request with your local database changes.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Upload</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Upload Community Rules Database</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{count} mod(s) were auto-updated.&lt;br&gt;&lt;br&gt;{summary}&lt;br&gt;&lt;br&gt;The updated versions won&apos;t appear until you refresh. Refresh now?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Successful updates:&lt;br&gt;</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Repository: {repo_url}&lt;br&gt;Destination: {dest}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The configured repo failed to clone/initialize!&lt;br&gt;&lt;br&gt;Are you connected to the Internet?&lt;br&gt;&lt;br&gt;Is your configured repo valid?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Please reconfigure a repository in settings!&lt;br&gt;A valid repository is a repository URL which is not empty and is prefixed with &quot;http://&quot; or &quot;https://&quot;</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>URL: {repo_url}&lt;br&gt;Error: {error}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>File not found:&lt;br&gt;{file_full_path}&lt;br&gt;Repository:&lt;br&gt;{repo_url}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Fork: {fork_name}&lt;br&gt;Please wait a moment for GitHub to set up the fork.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Pull request created successfully.&lt;br&gt;Do you want to open it in your web browser?&lt;br&gt;&lt;br&gt;URL: {url}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The changes were pushed to your fork successfully, but the pull request creation failed.&lt;br&gt;&lt;br&gt;You can manually create a pull request on GitHub.&lt;br&gt;&lt;br&gt;Error: {error}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Are you sure you want to upload the Community Rules database to GitHub?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{count} repositories were updated with their latest commits:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Updating databases...</source>
        <translation>Updating databases...</translation>
    </message>
    <message>
        <source>Failed to update databases</source>
        <translation>Failed to update databases</translation>
    </message>
    <message>
        <source>Database updates finished</source>
        <translation>Database updates finished</translation>
    </message>
</context>
<context>
    <name>MainWindow</name>
    <message>
        <source>Refresh</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Clear</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Restore</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Sort</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Save</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Save (unsaved changes)</source>
        <translation>Save (unsaved changes)</translation>
    </message>
    <message>
        <source>Run</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Main Content</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>File Search</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Troubleshooting</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Steam Client Integration</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>&lt;h3&gt;Would you like to enable Steam Client Integration for this instance?&lt;/h3&gt;</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>This will allow you to use RimSort features that require the Steam Client. This includes, among other things, unsubscribing from workshop mods and opening workshop links via the Steam Client. 
                &lt;br&gt;&lt;br&gt;
                You can change this in the settings under the Advanced tab.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>ACF Log Reader</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Player Log</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort {version} is available. Click to update.</source>
        <translation>RimSort {version} is available. Click to update.</translation>
    </message>
</context>
<context>
    <name>MenuBar</name>
    <message>
        <source>File</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Open Mod List…</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Append Mod List…</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Save Mod List As…</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Import</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>From Rentry.co</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>From Workshop collection</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Export</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>To Clipboard…</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>To Rentry.co…</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Mod List History…</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Open...</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimWorld</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Root Directory</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Config Directory</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Logs Directory</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Local Mods Directory</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Steam Mods Directory</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Settings…</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Exit</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Edit</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Cut</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Copy</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Paste</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Rule Editor…</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Ignore JSON Editor…</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Reset Warning Toggles</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Auto-add Translations</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>View</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Show Translation Status</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Download</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Download RimWorld Version</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Add Git Mod</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Add Zip Mod</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Browse Workshop</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Update Workshop Mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Update Git Mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>GitHub Mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Verify Game Files</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Instances</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Current: &quot;Default&quot;</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Backup Instance…</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Restore Instance…</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Clone Instance…</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Create Instance…</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Delete Instance…</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Textures</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Optimize Textures</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Delete .dds Textures</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Update</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Check for Updates…</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Check for Updates on Startup</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Help</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort Wiki…</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>From Save file…</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort GitHub…</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Reset Mod Colors</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>MenuBarController</name>
    <message>
        <source>Current: {current_instance}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Verify Game Files</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Are you sure you want to verify RimWorld&apos;s game files through Steam?&lt;br&gt;&lt;br&gt;This process cannot be canceled once it has started.</source>
        <translation type="unfinished"></translation>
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
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Show satisfied dependencies</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Show dependencies that are already fulfilled, in addition to missing ones</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Select All</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Add Selected &amp;&amp; Sort</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Sort Without Adding</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No dependencies found for any active mod.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>&lt;b&gt;Summary:&lt;/b&gt; {total_deps} total dependencies across {mods_with_deps} mods — ✅ {total_satisfied} fulfilled, ⚠️ {total_missing} missing ({total_local} local, {total_download} download) across {total_missing_per_mod} mod(s)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>&lt;b&gt;Summary:&lt;/b&gt; {total_deps} total dependencies across {mods_with_deps} mods — ✅ All {total_satisfied} dependencies fulfilled</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>  ✅ Satisfied: </source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Available locally - add to active list</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Needs to be downloaded - requires SteamCMD</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>
All dependencies are satisfied. No missing dependencies found.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Dependency Manager</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Open Workshop</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Download</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Workshop ID not found — open Workshop to find manually</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>MissingModPropertiesPanel</name>
    <message>
        <source>RimSort - Mods with Missing Properties</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Mods with Missing Properties detected!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The following mods are missing important properties that may cause issues:

• Missing Package ID: Mods without a valid Package ID in About.xml may have dependency and compatibility issues.
• Missing Publish Field ID: Workshop mods without a Publish Field ID may not support redownloads and update checking.

Please contact the mod authors to add these properties to their mods.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Delete Mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Add to Ignore List</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>MissingModsPrompt</name>
    <message>
        <source>RimSort - Missing mods found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>There are mods missing from the active mods list!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>
User-configured SteamDB database was queried. The following table displays mods available for download from Steam. 

Rimworld mods on Steam Workshop that share a packageId are &quot;variants&quot;. Please keep this in mind before downloading. 

Please select your preferred mod variant in the table below. You can also open each variant in Steam/Web browser to verify.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source># Variants</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Download with SteamCMD</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Download with Steam client</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>ModDeletionMenu</name>
    <message>
        <source>Delete optimized textures (.dds files only)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Mod directory was not empty. Please close all programs accessing files or subfolders in the directory (including your file manager) and try again.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Unable to delete mod</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Delete mod completely</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Delete mod (keep .dds textures)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Delete mod and unsubscribe from Steam</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Delete mod and resubscribe using Steam</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>An OS error occurred while deleting the mod.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No mods selected</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Confirm Complete Deletion</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Please select at least one mod to process.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Confirm DDS Deletion</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Confirm Selective Deletion</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>An error occurred while trying to {action} from Steam Workshop mods.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Deletion options</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Steam {action}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{action} Error</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>You have selected {selected_count} mod(s) for deletion.&lt;br&gt;{steam_count} of these are Steam Workshop mods that will also be {action_past}.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>&lt;br&gt;This operation will:&lt;br&gt;• Delete the selected mod directories from your filesystem&lt;br&gt;• {action_capitalized} Steam Workshop mods from your Steam account&lt;br&gt;&lt;br&gt;Do you want to proceed?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>unsubscribe</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>resubscribe</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>unsubscribed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>resubscribed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Successfully deleted {result.success_count} selected mods.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Deletion Incomplete</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to delete {result.failed_count} mod(s). Check logs for details.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{error_message} occurred at {path} with error code {error_code}.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>You have selected {selected_count} mod(s) for complete deletion.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>&lt;br&gt;This operation will permanently delete the selected mod directories from the filesystem.&lt;br&gt;&lt;br&gt;Do you want to proceed?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>You have selected {selected_count} mod(s) for DDS texture deletion.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>&lt;br&gt;This operation will only delete optimized textures (.dds files) from the selected mods.&lt;br&gt;&lt;br&gt;Do you want to proceed?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>You have selected {selected_count} mod(s) for selective deletion.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>&lt;br&gt;This operation will delete all mod files except for .dds texture files.&lt;br&gt;The .dds files will be preserved.&lt;br&gt;&lt;br&gt;Do you want to proceed?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Successfully initiated {action} from {len} Steam Workshop mod(s).&lt;br&gt;The process may take a few moments to complete.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Confirm Deletion and {action_capitalized}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Unknown error</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>ModInfoPanel</name>
    <message>
        <source>Name:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Summary:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>PackageID:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Authors:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Tags:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Mod Version:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Supported Version:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Folder Size:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Calculating...</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Path:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Steam URL:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>GitHub:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Version:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Last Touched:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Filesystem Modified:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Workshop Times:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Welcome to RimSort!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Put your personal mod notes here!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>(Update available)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>None</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>ModListItemInner</name>
    <message>
        <source>Contains custom C# assemblies (custom code)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Contains custom content (textures / XML)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Local mod that contains a git repository</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Local mod that can be used with SteamCMD</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Official RimWorld content by Ludeon Studios</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Installed locally</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Subscribed via Steam</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Translation available - This mod has a translation or is already localized</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No translation found - This mod does not have a translation installed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Not in latest save</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>In latest save</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Updated {time_ago}. Click to open the Workshop changelog.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Recently updated</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>ModListWidget</name>
    <message>
        <source>Open folder</source>
        <translation type="unfinished"></translation>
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
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Replace all tags...</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Remove all tags</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Open URL in browser</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Copy URL to clipboard</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Open mod in Steam</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Convert local mod to SteamCMD</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Convert SteamCMD mod to local</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Re-download mod with SteamCMD</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Update mod with git</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Convert Steam mod to local</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Re-subscribe mod with Steam</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Unsubscribe mod with Steam</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Remove mod from SteamDB blacklist</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Add mod to SteamDB blacklist</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Copy packageId to clipboard</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Edit mod with Rule Editor</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Toggle warning</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Find translations</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Open folder(s)</source>
        <translation type="unfinished"></translation>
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
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Convert local mod(s) to SteamCMD</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Convert SteamCMD mod(s) to local</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Re-download mod(s) with SteamCMD</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Update mod(s) with git</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Toggle warning(s)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Convert Steam mod(s) to local</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Re-subscribe mod(s) with Steam</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Unsubscribe mod(s) with Steam</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Tags</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Miscellaneous options</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Clipboard options</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Workshop mods options</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Add divider here</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Add Divider</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Divider name:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Are you sure?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>You have selected {len} git mods to be updated.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Do you want to proceed?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>You have selected {len} mods for deletion + re-download.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>You have selected {len} mods for unsubscribe.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>
Waylith provides compatibility stubs for 1.6</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Startup impact: {time}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Off-thread (loading screen): {time}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Measured {datetime} — total game startup: {time}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Measured {datetime}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Database not available</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Steam Workshop metadata database is not loaded. Please build the database first using the Database Builder.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No translations found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No translation mods were found for this mod in the Steam Workshop database.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Select Translation</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Found {count} translation(s). Select one to open:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Open</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Cancel</source>
        <translation type="unfinished"></translation>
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
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>You have selected {len} mods for resubscribe:(unsubscribe + subscribe).</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Add comment</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Enter a comment providing your reasoning for wanting to blacklist this mod: </source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Unable to add to blacklist</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Comment was not provided or entry was cancelled. Comments are REQUIRED for this action!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>This will remove the selected mod, </source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Replace tags</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Add tags</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Rename divider</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Expand</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Collapse</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Delete divider</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Rename Divider</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>New name:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>
Missing Dependencies:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>
Incompatibilities:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>
Incompatible (per other mod&apos;s rules):</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>
Should be Loaded After:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>
Should be Loaded Before:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Change mod color</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Reset mod color</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>&lt;br&gt;This operation will potentially delete .dds textures leftover. Steam is unreliable for this. Do you want to proceed?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>&lt;br&gt;Do you want to proceed?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>
Mod and Game Version Mismatch</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>
An alternative updated mod is recommended:
{alternative}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>
Alternative Dependencies:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Open folder in text editor</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Open folder(s) in text editor</source>
        <translation type="unfinished"></translation>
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
        <translation type="unfinished"></translation>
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
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Every save writes a snapshot of your mod list. Select a snapshot to compare it with the one before it, or hold Ctrl and select two snapshots to compare them directly.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Change</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Mod</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Restore Selected</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Export Selected…</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Edit Note…</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Open History Folder</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Close</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No snapshots yet</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Save your mod list to create one</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Oldest snapshot</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Nothing to compare against</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Comparing</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{old} → {new}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No differences</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Added to active ({n})</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Removed from active ({n})</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Reordered ({n})</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Newly installed / disabled ({n})</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No longer installed ({n})</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Source: {src}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Restore Mod List</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Load the active mod list from this snapshot ({ts})?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>This replaces the mods currently loaded in RimSort. Nothing is written to disk until you press Save.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Restore</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Restore failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Could not restore the selected snapshot.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Export snapshot</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Export failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Could not write the snapshot file.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Snapshot Note</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Note for {ts}:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Could not save note</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The snapshot note could not be written.</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>ModsPanel</name>
    <message>
        <source>Hide Filter Disabled</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Active [0]</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Tags</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Show tags in mod list</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Workshop Updated</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Database not available</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Steam Workshop metadata database is not loaded. Please build the database first using the Database Builder.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No Translations Found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No applicable translation mods were found for your active mod list.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Translations Added</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Successfully added {count} translation mods to the active list.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No New Translations</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>All found translation mods are already active.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Hide Filter Enabled</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Inactive [0]</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Search by...</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Name</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>PackageId</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Notes</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Author(s)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>PublishedFileId</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Version</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>0 warnings</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Click to only show mods with warnings</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Click to only show mods with errors</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Check &quot;Use This Instead&quot; Database</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Color</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Check Dependencies</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Active</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Inactive</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Modified Time</source>
        <translation>Modified Time</translation>
    </message>
    <message>
        <source>Author</source>
        <translation>Author</translation>
    </message>
    <message>
        <source>Folder Size</source>
        <translation>Folder Size</translation>
    </message>
    <message>
        <source>Toggle sort order</source>
        <translation>Toggle sort order</translation>
    </message>
    <message>
        <source>Desc</source>
        <translation>Desc</translation>
    </message>
    <message>
        <source>Asc</source>
        <translation>Asc</translation>
    </message>
    <message>
        <source>Calculating folder sizes...</source>
        <translation>Calculating folder sizes...</translation>
    </message>
    <message>
        <source>Sort inactive mods by</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>0 new</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Click to only show active mods not in latest save</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>0 updated</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Click to only show recently updated mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{padding}{count} updated</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{padding}{num} warning(s)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{padding}{num} error(s)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{padding}{count} new</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>ModsPanelController</name>
    <message>
        <source>Confirm Resetting Warning Toggles</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Are you sure you want to reset all warning/error toggles?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Reset All</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Cancel</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Confirm Resetting Mod Colors</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Are you sure you want to reset all mod colors?</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>PlayerLogTab</name>
    <message>
        <source>File Info</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Path:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Size:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Modified:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Statistics</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Loading file... %p%</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Total Lines: {total_lines}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Infos: {infos}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Keybinds: {keybinds}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Mod Issues: {mod_issues}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Warnings: {warnings}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Errors: {errors}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Exceptions: {exceptions}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>All Issues: {all_issues}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Auto Load Game Log on Startup</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>If checked, the Game log will be loaded automatically on startup.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Enable Real-Time Log Monitoring</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Enable real-time monitoring of Player.log file changes.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Refresh</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Export</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Clear Log Display</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Load Game Log</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Loads the game&apos;s Player.log file.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Load Log from File</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Open a file dialog to select a log file</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Load Log from Link</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Load log content from a URL</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Search and Filter</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Search log entries...</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>All Entries</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Infos Only</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Keybinds Only</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Mod Issues</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Warnings Only</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Errors Only</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Exceptions Only</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>All Issues</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Filter by mod name...</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Highlight Color</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Pick color for search and navigation highlighting</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Previous</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Next</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Quick Navigation</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Scroll to End</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Scroll to the end of the log display</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Reading file... %p%</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Path: Loaded from URL: {url}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Path: Loaded from URL</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Size: {size:,} bytes</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Modified: N/A</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Path: N/A</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Size: N/A</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Player log file not found.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Reading log from URL... %p%</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Enter URL:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Log loaded successfully from URL</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to load log from URL</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed due to error: {error}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Path: {path_str}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Size: {size_str}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Modified: {modified_str}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Info</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Keybind</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Mod_issue</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Warning</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Error</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Exception</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Jump to previous {lower} entry</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Jump to next {lower} entry</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Total Lines: 0</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Infos: 0</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Keybinds: 0</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Mod Issues: 0</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Warnings: 0</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Errors: 0</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Exceptions: 0</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>All Issues: 0</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Controls</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Pick Highlight Color</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>Rentry Auth Code Not Found </name>
    <message>
        <source>RimSort can work without rentry auth code. But To enable full functionality of renry.co you need to email support@rentry.co and request an auth code. Then paste it into Settings -&gt; Advanced -&gt; Rentry Auth.</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>RentryError</name>
    <message>
        <source>Failed to fetch Rentry Content</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Rentry returned status code: {code}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort failed to fetch the content from the provided Rentry link. This may be due to an invalid link, your internet connection, or Rentry.co being down. It may also be the result of a captcha. Please try again later.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Network Error</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Network error occurred while processing Rentry, Please check your internet connection.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Rentry Auth Code Not Found</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>RentryImport</name>
    <message>
        <source>Enter Rentry.co link</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Enter the Rentry.co link:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Invalid Rentry Link</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Invalid Rentry link, Please enter a valid Rentry link.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Error</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>An error occurred: {e}</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>RentryUpload</name>
    <message>
        <source>Error</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>An error occurred: {e}</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>RimSort</name>
    <message>
        <source>RimSort Already Running</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Another instance of RimSort is already running.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Please close the existing instance before starting a new one.</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>RuleEditor</name>
    <message>
        <source>No mod currently being edited</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>About.xml (loadAfter)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>About.xml (loadBefore)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Community Rules (loadAfter)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Community Rules (loadBefore)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Force load at bottom of list</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>User Rules (loadAfter)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>User Rules (loadBefore)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Name</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>PackageId</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Rule source</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Rule type</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Comment</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Save rules to communityRules.json</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Save rules to userRules.json</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Search mods by name</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort - Rule Editor</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Duplicate rule</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Tried to add duplicate rule.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Skipping creation of duplicate rule!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Enter comment</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Enter a comment to annotate why this rule exists.
                      This is useful for your own records, as well as others.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Rules from mods&apos;s About.xml cannot be modified. Only &apos;Community Rules&apos; and &apos;User Rules&apos; are allowed.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Rules can be Modified.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Editing rules for: {name}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Show About.xml rules</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Edit Community Rules</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Edit User Rules</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Hide About.xml rules</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Lock Community Rules</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Lock User Rules</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Enter a comment to annotate why this rule exists.This is useful for your own records, as well as others.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Enter a comment to annotate why this rule exists. This is useful for your own records, as well as others.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Open this mod in the editor</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Remove this rule</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>About.xml (incompatibilitiesWith)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Community Rules (incompatibilitiesWith)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>User Rules (incompatibilitiesWith)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Force load at top of list</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>RunnerPanel</name>
    <message>
        <source>Clear the text currently displayed by the runner</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Re-run the process last used by the runner</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Kill a process currently being executed by the runner</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Save the current output to a file</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Save Runner Output</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Text files (*.txt)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>SteamCMD downloader</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>SteamCMD failed to download mod(s)! Would you like to retry download of the mods that failed?&lt;br&gt;&lt;br&gt;Click &apos;Show Details&apos; to see a list of mods that failed.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Process Complete</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Process complete, you can close the window.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Close Window</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Ok</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>SteamCMD Downloader Login error</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>SteamCMD reported a login error. Please ensure you are connected to internet and steamcmd is not blocked by your firewall.</source>
        <translation type="unfinished"></translation>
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
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Search complete</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>Settings</name>
    <message>
        <source>Settings Load Error</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>If you proceed, a backup of the corrupted file will be saved to {corrupted_path}.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Proceed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Exit RimSort</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Settings Recovery Failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort failed to recover your settings from the backup. You may be able to manually recover your settings by restoring &quot;settings.json.backup&quot; or &quot;settings.json.backup.old&quot; from {backups_folder} to {settings_file}.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Your settings file seems to be corrupted and cannot be loaded.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort found a backup at {backup_path}. Do you want to attempt to recover your settings from this backup?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort found an old backup at {backup_path}. Do you want to attempt to recover your settings from this backup?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No backup file was found, RimSort will reset your settings to defaults.</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>SettingsController</name>
    <message>
        <source>Steam Integration</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Reset to defaults</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Are you sure you want to reset all settings to their default values?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The selected game folder does not contain a valid RimWorld executable.&lt;br&gt;&lt;br&gt;Please select a valid game location.&lt;br&gt;&lt;br&gt;Windows: RimWorld.exe, RimWorldWin64.exe or RimWorldWin.exe&lt;br&gt;&lt;br&gt;Mac: RimWorld.app or RimWorldMac.app&lt;br&gt;&lt;br&gt;Linux: RimWorld, RimWorldLinux64 or RimWorldLinux&lt;br&gt;&lt;br&gt;RimWorld.exe, RimWorldWin64.exe or RimWorldWin.exe for Windows builds on Linux</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The selected local mods folder location is not a valid directory.&lt;br&gt;&lt;br&gt;Please select a valid folder for local mods.&lt;br&gt;&lt;br&gt;The local mods folder should be the &apos;Mods&apos; subfolder within the game content directory.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Game content not found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The game executable is valid, but RimSort could not locate its content.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Version and mod discovery are incomplete. Check the game content paths.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The selected config folder is not a directory.&lt;br&gt;&lt;br&gt;Please select an existing config folder.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Invalid Game Location</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Could not save the Save button blinking preference.</source>
        <translation>Could not save the Save button blinking preference.</translation>
    </message>
    <message>
        <source>Invalid Local Mods Folder</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Invalid Config Folder</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>SettingsDialog</name>
    <message>
        <source>Settings</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Reset to Defaults</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Cancel</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>OK</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Locations</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Clear All Locations</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Autodetect</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Open…</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Choose…</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Clear…</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Use Default</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Leave empty to use default location</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Game Launch</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Databases</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Automatically backup saves on first daily launch</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>If enabled, RimSort will automatically backup saves on the first daily launch.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Number of backups to keep:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The number of backups to keep. Set to -1 to keep all backups, 0 to delete all.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Number of saves to compress:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The number of recent saves to include in the backup. Set to -1 to compress all saves, 0 to compress none.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>None</source>
        <translation type="unfinished"></translation>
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
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>GitHub</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Upload…</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Download…</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>URL</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>https://github.com/.../archive/refs/heads/main.zip</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Local File</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Community Rules database</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>community rules database</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Steam Workshop database</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>&quot;No Version Warning&quot; Database</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>&quot;Use This Instead&quot; Database</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Sorting</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Alphabetically</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Topologically</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Game location</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Config location</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Steam mods location</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Local mods location</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Instance folder location (optional)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Backup Settings</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Integration with recent save</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Mod list history</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Save a snapshot of the mod list every time it is saved</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>If enabled, RimSort writes a timestamped copy of the active and inactive mod lists on every save so you can compare them later (File → Mod List History…).</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Number of snapshots to keep:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The number of mod list snapshots to keep. Set to -1 to keep all.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimWorld Versions Database</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Auxiliary Metadata DB deletion time limit in seconds. (Delete instantly 0, Never Delete -1)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>To enable editing of this time limit, enable the checkbox (Enable editing) on the right.
After a mod is deleted, this is the time we wait until this mod item is deleted from the Auxiliary Metadata DB.
This Auxiliary DB contains info for mod colors, toggled warning, user notes etc.
This basically preserves your mod coloring, user notes etc. for this many seconds after deletion.
(This applies to deletion outside of RimSort too)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Sorting Method</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Dependencies Handling Behavior</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Use dependency rules for sorting.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>If enabled, also uses moddependencies as loadTheseBefore, and mods will be sorted such that dependencies are loaded before the dependent mod.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Prompt user to download dependencies when click in Sort</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>XML Parsing Behavior</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>When enabled, *ByVersion tags take precedence over the base tags, 
If a matching version tag exists but is empty, the base tag is ignored. 
e.g.(modDependenciesByVersion, loadAfterByVersion, loadBeforeByVersion, incompatibleWithByVersion, descriptionsByVersion)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Case-insensitive About.xml lookup</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Enable case-insensitive lookup for About/About.xml.
Some mods use incorrect casing (e.g., about/about.xml) which breaks on
case-sensitive filesystems (Linux). Per the RimWorld modding spec, the
correct path is About/About.xml.
See: https://www.rimworldwiki.com/wiki/Modding_Tutorials/About.xml</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Mod list options</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Notifies to download mods that may be missing in the active modlist</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Notifies and displays the mods that have the same packageid</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Show startup load time per mod</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Shows each mod&apos;s game startup time, measured by the &apos;Loading Progress&apos; mod. Requires that mod with its &apos;Track startup loading impact&apos; setting enabled, and a saved startup impact report (StartupImpactData.xml in the RimWorld save data folder).</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Hides invalid mods, not recommended to enable</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Inactive Mods Sorting</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Save inactive mods sort state</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>DB Builder</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>When building the database:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Get PublishedFileIDs from locally installed mods.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Mods you wish to update must be installed, as the initial DB is built including data from mods&apos; About.xml files.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Get PublishedFileIDs from the Steam Workshop.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Mods to be updated don&apos;t have to be installed, as the initial DB is built by scraping the Steam Workshop.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Query DLC dependency data with Steamworks API</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Update database instead of overwriting</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Steam API key:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Download all published Workshop mods via:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>SteamCMD</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Steam</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Compare Databases</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Merge Databases</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Build Database</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Database expiry in seconds for example, 604800 for 7 days. and 0 for no expiry.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Internal Tools</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Validate downloaded mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Automatically clear depot cache</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Automatically clear the depot cache before downloading mods through SteamCMD.
This may potentially prevent some issues with downloading mods such as download failures and deleted mods repopulating.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>SteamCMD installation location</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Clear depot cache</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Clear the depot cache manually. This may be useful if you encounter issues with downloading mods through SteamCMD.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Import .acf</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Delete .acf</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Install SteamCMD</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>todds</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Quality preset</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Optimized - Recommended for RimWorld</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>If -p as in path is not specified, path from current active or all mods selection will be used.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>When optimizing textures</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Optimize active mods only</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Optimize all mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Enable dry-run mode</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Overwrite existing optimized textures</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Automatically run todds before launching the game</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Text Editor command location</source>
        <translation type="unfinished"></translation>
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
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Enable to use theme / stylesheet instead of system Theme</source>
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
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Open Theme Location</source>
        <translation type="unfinished"></translation>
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
        <source>What each column of the mods table shows, from left to right. A preset fills the slots with its own columns, and the slots you then set are kept as that preset&apos;s.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Fill the slots below with these columns</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Slot {number}</source>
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
        <source>The file that lists your categories and the mods in them. It lives beside RimSort&apos;s other databases, in one place for every profile.</source>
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
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Font Size</source>
        <translation type="unfinished"></translation>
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
        <source>Select Language (Restart required to apply changes)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort restart required for some settings</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>How active mods are marked in the list on the right.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Constrain dialogues to main window monitor</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Main Window Launch State</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Browser Window Launch State</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Settings Window Launch State</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Custom Width:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Custom Height:</source>
        <translation type="unfinished"></translation>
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
        <translation type="unfinished"></translation>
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
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Enable debug logging</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Enable watchdog file monitor daemon</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Hide invalid mods when filtering</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Show duplicate mods warning</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Show recently updated mods indicator</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Shows an icon on Steam Workshop mods that were updated within the configured number of days. The update time is refreshed when RimSort refreshes its metadata.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Days to consider a mod recently updated:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Check for mod updates on refresh</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Enable Steam client integration</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Download missing mods automatically</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Appearance</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Disable Save button blinking</source>
        <translation>Disable Save button blinking</translation>
    </message>
    <message>
        <source>Render Unity Rich Text in mod descriptions</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Enable this option to render Unity Rich Text in mod descriptions. Images will not be displayed.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Update databases on startup</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Enable this option to automatically update enabled databases when RimSort starts. This will check for updates and download them if available.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Rentry Auth:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Obtain rentry auth code by emailing: support@rentry.co</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>GitHub username:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>GitHub personal access token:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Edit Game Run Arguments:</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Should be like: C:\Program Files (x86)\Steam\steamapps\common\RimWorld</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Should be like: C:\Users\UserName\AppData\LocalLow\Ludeon Studios\RimWorld by Ludeon Studios\Config</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Only if you use steam should be like: C:\Program Files (x86)\Steam\steamapps\workshop\content\294100</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>should be like: C:\Program Files (x86)\Steam\steamapps\common\Rimworld\Mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Launch game via Steam protocol (enables Steam overlay)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>If enabled, RimSort will launch the game using the Steam protocol (steam://rungameid/294100) instead of directly running the executable. This enables the Steam overlay. Note: This requires Steam to be running and will ignore custom launch arguments.</source>
        <translation type="unfinished"></translation>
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
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Enable editing</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>This enables the editing of the time limit for Aux Metadata DB data deletion.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Alphabetical sorting may produce incorrect results with complex mod lists. Topological sorting is recommended.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>(Deprecated — use Topological instead)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Delete before update</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>This is useful if you want to ensure clean mod updates.</source>
        <translation type="unfinished"></translation>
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
        <source>The column shown in this slot</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Open the folder that holds this file</source>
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
        <source>Alert sounds</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The sound RimSort plays when a message box appears. System default leaves it to the operating system, at the system&apos;s volume. Each of RimSort&apos;s sets has tones of its own.</source>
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
        <source>Min is {MIN_SIZE} and Max is {MAX_SIZE}. Values outside this range will be reset to defaults.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Maximized</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Normal</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Custom size</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Apply mod coloring to background instead of text</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Compare mod lists with the recent save file</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Clear also moves DLC</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Custom todds command</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>eg: {todds_example}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Automatically delete .dds files if no corresponding .png file exists</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>This will delete .dds files that are not paired with a .png file,

This checks may take few seconds depending on the number of .dds files present.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Prefer versioned About.xml tags over base tags</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>External Tools</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Additional Arguments (Opening Folders)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Additional Arguments (Opening Single File)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Use alternativePackageIds as satisfying dependencies</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>If enabled, an alternativePackageIds entry in About.xml can satisfy a mod&apos;s dependency when the main dependency is missing. 
E.g., &apos;oels.vehiclemapframework&apos;, alternatives: &apos;oels.vehiclemapframework.dev&apos;</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Include mod notes in mod name search filter</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>This option will include searching mod notes when searching by mod name.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Create backup before RimSort update</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Recommended to keep this enabled as it creates a backup before updating RimSort, This helps prevent any unwanted changes or data getting deleted.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Maximum number of backups to keep:</source>
        <translation type="unfinished"></translation>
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
        <translation type="unfinished">Author</translation>
    </message>
    <message>
        <source>Modified Time</source>
        <translation type="unfinished">Modified Time</translation>
    </message>
    <message>
        <source>Workshop Updated</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Folder Size</source>
        <translation type="unfinished">Folder Size</translation>
    </message>
    <message>
        <source>PackageId</source>
        <translation type="unfinished"></translation>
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
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Your RimSort settings file is corrupt.
Please choose one of the following options to proceed.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Unable to parse settings file!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Open Settings Folder</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Reset Settings</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Exit RimSort</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>Status</name>
    <message>
        <source>Update available</source>
        <translation>Update available</translation>
    </message>
    <message>
        <source>Restored mod list to last saved ModsConfig.xml state</source>
        <translation>Restored mod list to last saved ModsConfig.xml state</translation>
    </message>
</context>
<context>
    <name>SteamBrowser</name>
    <message>
        <source>Add Mods by Workshop ID</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Mod Downloader</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Add to List</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Clear List</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Download mod(s) (SteamCMD)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Download mod(s) (Steam app)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Add to list</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Enter one or more Workshop IDs (one per line or separated by commas):</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No publishedfileid found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Unable to parse publishedfileid from url, Please check if url is in the correct format</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Add Collection</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>How would you like to add the collection?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>You can choose to add all mods from the collection or only the ones you don&apos;t have installed.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Add All Mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Add Missing Mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>SteamCMD downloader</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Empty list of mods returned, unable to add collection to list!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Please reach out to us on Github Issues page or&lt;br&gt;#rimsort-testing on the Rocketman/CAI discord</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>You already have these mods in your download list!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Skipping the following mods which are already present in your download list!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Remove mod from list</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>SteamcmdInterface</name>
    <message>
        <source>RimSort - SteamCMD setup</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort was unable to find SteamCMD installed in the configured prefix:&lt;br&gt;</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Do you want to setup SteamCMD?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Depot Cache Cleared</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>SteamCMD depot cache was already cleared.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>SteamCMD depot cache has been cleared.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Re-create Symlink?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>An existing symlink already exists. Would you like to delete and re-create the symlink?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The symlink makes SteamCMD download mods to the local mods folder and is required for SteamCMD mod downloads to work correctly.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Existing symlink: {symlink_destination_path}&lt;br&gt;&lt;br&gt;New symlink:&lt;br&gt;[{symlink_source_path}] -&gt; </source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Existing destination: {symlink_destination_path}&lt;br&gt;&lt;br&gt;New symlink:&lt;br&gt;[{symlink_source_path}] -&gt; </source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>New symlink:&lt;br&gt;[{symlink_source_path}] -&gt; </source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The symlink destination path already exists. Would you like to remove the existing destination and create a new symlink in it&apos;s place?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Create Symlink?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Do you want to create a symlink?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>&amp;Yes</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>&amp;Don&apos;t Ask Again</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>SteamCMD cannot run on this system</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>SteamCMD is installed but cannot be executed on this system.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The SteamCMD binary needs a 32-bit system library that is not installed:&lt;br&gt;&lt;b&gt;{loader}&lt;/b&gt;&lt;br&gt;&lt;br&gt;Install the 32-bit runtime for your distribution, usually:&lt;br&gt;&lt;b&gt;{hint}&lt;/b&gt;</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>SteamCMD binary: {binary}</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>SteamworksInterface</name>
    <message>
        <source>Steam Not Detected</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Steam Integration Unavailable</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort could not detect Steam client or it may be unresponsive.&lt;br&gt;&lt;br&gt;Please make sure Steam is installed and running.&lt;br&gt;&lt;br&gt;If you are a Steam user, please check that Steam is running and that you are logged in.&lt;br&gt;&lt;br&gt;Try restarting Steam.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>If you are still facing issues even after Steam is installed and running, please report this issue to https://github.com/RimSort/RimSort/issues</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Snap Steam Detected</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>For full Steam support, please install native Steam from the official repository.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Snap Steam is sandboxed and incompatible with Steamworks API</source>
        <translation type="unfinished"></translation>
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
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>new-tag, qol, framework</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Select all</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Select none</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>OK</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Cancel</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>TaskProgressWindow</name>
    <message>
        <source>Cancel</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>ThemeController</name>
    <message>
        <source>Theme path Error</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Stylesheet path does not exist for theme &apos;{theme_name}&apos; Resetting to default theme &apos;{default_theme}&apos;.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Theme Error</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to apply theme: {selected_theme_name},Resetting to default theme: {self.default_theme}</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>ToddsInterface</name>
    <message>
        <source>ERROR: todds was not found. If you are running from source, please ensure you have followed the correct steps in the {development_guide_url} 

Please reach out to us for support at: {support_url}</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>TroubleshootingController</name>
    <message>
        <source>Process complete</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Process complete, wait for steam to complete further process.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Steam Launch Failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Steam Workshop Redownload</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Deleted all files in the {config_dir} successfully.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No files found in {config_dir} for deletion.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Deleted {item} successfully.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Confirm Changes</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Are you sure you want to apply these changes? This cannot be undone.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>This will delete the selected files. Make sure you have backups if needed.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Game content not found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Cannot clear local mods until the game content location is resolved.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Confirm Clear</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Successfully deleted all mods and resetting ModsConfig.xml to vanilla state.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Error</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to reset ModsConfig.xml.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Export failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{mods_config} does not exist, skipping mod export.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Export Mod List</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The selected file is not a valid mod list file.&lt;br&gt;Expected RimWorld ModsConfig XML or RimSort JSON export.&lt;br&gt;Details: {e}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The selected file is not a valid mod list file.&lt;br&gt;Details: {e}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Successfully deleted Steam&apos;s downloading folder.&lt;br&gt;Restart Steam for the changes to take effect.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Could not delete Steam&apos;s downloading folder.&lt;br&gt;Please delete it manually: Steam/steamapps/downloading&lt;br&gt;Details: {e}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No installed games found in this Steam library folder.&lt;br&gt;You may have games installed in a different Steam library folder or drive.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>This will verify all {len} games in your Steam library.&lt;br&gt;This may take a while. Continue?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Steam will now verify {len} games.&lt;br&gt;You can monitor progress in the Steam client.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Could not repair Steam library.&lt;br&gt;Please verify your games manually through Steam.&lt;br&gt;Details: {e}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>ACF File Not Found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Could not find the Steam Workshop ACF file at:&lt;br&gt;{acf_path}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>This will remove stale workshop entries from the ACF metadata file for mods that no longer exist on disk.&lt;br&gt;&lt;br&gt;A backup will be created before any changes are made.&lt;br&gt;&lt;br&gt;Continue?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Clean Orphaned Workshop Items</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Cleanup Complete</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Removed {count} orphaned workshop entries.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No Orphans Found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No orphaned workshop entries were found. The ACF file is clean.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Cleanup Failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to clean orphaned workshop items.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Location Error</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Confirm Export</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Could not automatically start game installation through Steam.&lt;br&gt;&lt;br&gt;Please manually verify/install the game through Steam.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Deleted all files in the Steam mods directory.&lt;br&gt;&lt;br&gt; Trying to restart Steam to trigger automatic redownload of subscribed mods.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Mods have been deleted. Please restart Steam to trigger automatic redownload of subscribed mods.&lt;br&gt;&lt;br&gt;If mods don&apos;t download automatically, try:&lt;br&gt;1. Restart Steam&lt;br&gt;2. Verify game files in Steam&lt;br&gt;3. Visit the Workshop page of each mod</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Are you sure you want to delete all mods?&lt;br&gt;&lt;br&gt;WARNING: This will permanently delete all mods in your Mods folder and reset to vanilla state.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Export current mod list to file?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to export mod list.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Import failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{mods_config} does not exist, skipping mod import.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Import Mod List</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Confirm Import</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Import mod list from file?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>This will overwrite your current mod list.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to import mod list</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Cache Cleared</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Cache Clear</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Steam&apos;s downloading folder is already empty.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Cache Clear Failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Steam Action Failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>No Games Found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Confirm Library Repair</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Library Repair Started</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Path not set, Please check your settings and Try again.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Process failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Could not process: {item}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Failed to process item: {item} due to the following error: {e}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Steam user Check failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>You are not a Steam user, or Path not set, Please check settings and try again.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Error: {e}</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>TroubleshootingDialog</name>
    <message>
        <source>Game Files Recovery</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>If you&apos;re experiencing issues with your game, you can try the following recovery options. Steam will automatically redownload any deleted files on next launch.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Reset game files (Preserves local mods, deletes and redownloads game files)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Deletes and redownloads game files but keeps your local mods intact.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Reset Steam Workshop mods (Deletes and redownloads all Steam mods)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Deletes all Steam Workshop mods and triggers redownload.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Reset mod configurations (Preserves ModsConfig.xml and Prefs.xml)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Deletes mod configuration files except ModsConfig.xml and Prefs.xml.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Reset game configurations (ModsConfig.xml, Prefs.xml, KeyPrefs.xml)*</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Deletes game configuration files including ModsConfig.xml, Prefs.xml, and KeyPrefs.xml.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>After resetting game configurations, launch the game directly through Steam to regenerate ModsConfig.xml, then restart RimSort.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Apply Recovery</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Cancel</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Mod Configuration Options</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Manage your mod configurations and load order. These options help you organize and share your mod setup.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Save your current mod list to a .xml file to share with others.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Clean Orphaned Mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Remove stale workshop entries for mods no longer on disk</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Export Mod List</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Export your current mod list to a file</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Import a mod list in .xml format from another player</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Import Mod List</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Import a mod list from a file</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Delete all mods and reset to vanilla state</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Steam Utilities</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Delete Steam&apos;s downloading folder to fix download issues</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Check and repair RimWorld game files</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Verify integrity of all installed Steam games</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Warning: These operations will delete selected files permanently!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Troubleshooting</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Export List</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Import List</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Reset to Vanilla</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>This will delete all mods in your Mods folder and reset to vanilla state</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Clear All Mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Steam-specific utilities to help resolve download and game file issues.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Clear Download Cache</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Verify Game Files</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Repair Steam Library</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>UpdateManager</name>
    <message>
        <source>RimSort update found</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>An update to RimSort has been released: {latest_tag_name}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Downloading RimSort {tag_name} release...</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Creating backup... (this may take several minutes)</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Update downloaded</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>You are running RimSort {current_version}&lt;br&gt;Do you want to update now?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Do you want to proceed with the update?</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>&lt;br&gt;Successfully retrieved latest release.&lt;br&gt;The update will be installed from: {update_source_path}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Requests will be accepted again {when}.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort Update Error</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>GitHub&apos;s API rate limit has been reached</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Too many requests were sent from your network, so GitHub declined this update check. Nothing is wrong with your installation.&lt;br&gt;&lt;br&gt;{reset}&lt;br&gt;&lt;br&gt;Adding a GitHub personal access token under Settings - Advanced raises the limit substantially and usually removes this.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Checking for RimSort updates...</source>
        <translation>Checking for RimSort updates...</translation>
    </message>
    <message>
        <source>Creating Backup</source>
        <translation>Creating Backup</translation>
    </message>
    <message>
        <source>Backup timed out. Waiting for the backup to stop...</source>
        <translation>Backup timed out. Waiting for the backup to stop...</translation>
    </message>
    <message>
        <source>Backup timed out. The update was stopped.</source>
        <translation>Backup timed out. The update was stopped.</translation>
    </message>
    <message>
        <source>Failed to create a backup before updating. Do you want to continue without a backup?</source>
        <translation>Failed to create a backup before updating. Do you want to continue without a backup?</translation>
    </message>
    <message>
        <source>Backing up files: {current} / {total}</source>
        <translation>Backing up files: {current} / {total}</translation>
    </message>
    <message>
        <source>No compatible update download was found. Your installation has not been changed.&lt;br&gt;&lt;br&gt;Check &lt;a href=&quot;https://github.com/RimSort/RimSort/releases&quot;&gt;RimSort releases&lt;/a&gt; for a download matching your operating system and CPU architecture.</source>
        <translation>No compatible update download was found. Your installation has not been changed.&lt;br&gt;&lt;br&gt;Check &lt;a href=&quot;https://github.com/RimSort/RimSort/releases&quot;&gt;RimSort releases&lt;/a&gt; for a download matching your operating system and CPU architecture.</translation>
    </message>
    <message>
        <source>&lt;br&gt;&lt;br&gt;AppImage installations require a compatible AppImage download.</source>
        <translation>&lt;br&gt;&lt;br&gt;AppImage installations require a compatible AppImage download.</translation>
    </message>
    <message>
        <source>RimSort could not read its current version, so it cannot safely check for updates.</source>
        <translation>RimSort could not read its current version, so it cannot safely check for updates.</translation>
    </message>
    <message>
        <source>Download a stable release manually from &lt;a href=&quot;https://github.com/RimSort/RimSort/releases/latest&quot;&gt;the RimSort releases page&lt;/a&gt;.</source>
        <translation>Download a stable release manually from &lt;a href=&quot;https://github.com/RimSort/RimSort/releases/latest&quot;&gt;the RimSort releases page&lt;/a&gt;.</translation>
    </message>
</context>
<context>
    <name>UseThisInsteadPanel</name>
    <message>
        <source>RimSort - Replacements found for Workshop mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>There are replacements available for Workshop mods!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The following table displays Workshop mods with suggested replacements according to the &quot;Use This Instead&quot; database, grouped by replacement mod.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Do nothing and exit</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Select</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Select all Originals</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Select all Replacements</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Delete Selected Mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Installed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Not Installed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Group {0}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Original</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Replacement [{0}]</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>WorkshopModUpdaterPanel</name>
    <message>
        <source>RimSort - Updates found for Workshop mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>There are updates available for Workshop mods!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Update Mods with SteamCMD</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Update Mods with Steam</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Delete Selected Mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>
The following table displays Workshop mods available for update from Steam.</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>_UploadLogDialog</name>
    <message>
        <source>Uploading Log...</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Log Upload Successful</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Log file uploaded successfully! Copied URL to clipboard.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Log Upload Failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Log file upload failed!</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Please check your internet connection and try again.</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>check_if_pfids_blacklisted</name>
    <message>
        <source>Download blacklisted mods</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Skip blacklisted mods</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>copy_to_clipboard_safely</name>
    <message>
        <source>Failed to copy to clipboard.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort failed to copy the text to your clipboard. Please copy it manually.</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>dialog</name>
    <message>
        <source>Invalid Game Location</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Invalid Config Folder</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Invalid Local Mods Folder</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>find_circular_dependencies</name>
    <message>
        <source>Unable to Sort</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort found circular dependencies in your mods list. Please see the details for dependency loops.</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>launch_game_process</name>
    <message>
        <source>Game launch failed</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Unable to launch RimWorld</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort could not start RimWorld as the game folder is empty or invalid: [{game_install_path}] Please check that the game folder is properly set and that the RimWorld executable exists in it.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Invalid game folder</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort could not validate the RimWorld executable in the specified folder: {game_install_path}. Please check that this directory is correct and contains a valid RimWorld game executable.</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>panel</name>
    <message>
        <source>Export Success</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Successfully exported {count} items to {file_path}</source>
        <translation type="unfinished"></translation>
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
        <source>Failed to remove directory</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort tried to remove a directory that does not exist.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Directory does not exist: {path}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort tried to remove a directory that is not a directory.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Path is not a directory: {path}</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>An OSError occurred while trying to remove a directory.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>{e.strerror} occurred at {e.filename} with error code {error_code}.</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>self.dialog</name>
    <message>
        <source>Clear all locations</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Are you sure you want to clear all locations?</source>
        <translation type="unfinished"></translation>
    </message>
</context>
<context>
    <name>validate_rimworld_mods_list</name>
    <message>
        <source>Unable to read data</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort was unable to read the supplied mods list.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>The supplied mods list may be missing or invalid. If you just (re)installed RimWorld, you may need to run it once to generate the mods list.</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>RimSort was unable to read the supplied mods list because it may be invalid or missing.</source>
        <translation type="unfinished"></translation>
    </message>
</context>
</TS>
