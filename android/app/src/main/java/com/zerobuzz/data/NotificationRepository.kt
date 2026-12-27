package com.zerobuzz.data

import android.content.Context
import android.os.Environment
import android.util.Log
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.util.UUID
import java.util.concurrent.Executors

/**
 * Persists deduplicated notification history and user feedback corrections across model updates.
 */
internal class NotificationRepository(private val lock: Any) {

    companion object {
        private const val TAG = "NotificationRepository"
        private const val HISTORY_FILE = "notification_history.json"
        private const val CORRECTIONS_FILE = "user_corrections.json"
        private const val DOWNLOADS_CORRECTIONS_FILE = "zerobuzz_corrections.json"
        private val WHITESPACE_REGEX = Regex("\\s+")
    }

    private val ioExecutor = Executors.newSingleThreadExecutor()
    private val userCorrections = mutableListOf<UserCorrection>()

    private val _notifications = MutableStateFlow<List<NotificationRecord>>(emptyList())
    val notifications: StateFlow<List<NotificationRecord>> = _notifications.asStateFlow()

    fun load(context: Context) {
        loadUserCorrections(context)
        loadNotificationHistory(context)
    }

    fun recordNotification(context: Context, record: NotificationRecord) {
        val snapshot: List<NotificationRecord>
        synchronized(lock) {
            val key = notificationKey(record.packageName, record.title, record.text)
            val current = _notifications.value.toMutableList()
            val existingIndex = current.indexOfFirst {
                notificationKey(it.packageName, it.title, it.text) == key
            }

            if (existingIndex != -1) {
                val existing = current.removeAt(existingIndex)
                current.add(
                    0,
                    existing.copy(
                        timestamp = maxOf(existing.timestamp, record.timestamp),
                        appName = record.appName,
                        channelId = record.channelId,
                        isBlocked = record.isBlocked
                    )
                )
            } else {
                current.add(0, record)
            }

            _notifications.value = current
            snapshot = current.toList()
        }
        persistHistoryAsync(context, snapshot)
    }

    fun togglePreference(context: Context, id: String) {
        val historySnapshot: List<NotificationRecord>
        val correctionsSnapshot: List<UserCorrection>
        synchronized(lock) {
            val current = _notifications.value.toMutableList()
            val index = current.indexOfFirst { it.id == id }
            if (index == -1) return

            val item = current[index]
            val newBlocked = !item.isBlocked
            val correctedLabel = if (newBlocked) 1 else 0
            val originalLabel = if (item.isBlocked) 1 else 0

            current[index] = item.copy(
                isBlocked = newBlocked,
                isUserOverridden = true,
                userOverrideLabel = correctedLabel
            )
            _notifications.value = current

            val key = notificationKey(item.packageName, item.title, item.text)
            userCorrections.removeAll { notificationKey(it.packageName, it.title, it.text) == key }
            userCorrections.add(
                0,
                UserCorrection(
                    title = item.title,
                    text = item.text,
                    packageName = item.packageName,
                    originalLabel = originalLabel,
                    correctedLabel = correctedLabel
                )
            )

            historySnapshot = current.toList()
            correctionsSnapshot = userCorrections.toList()
        }
        persistHistoryAsync(context, historySnapshot)
        persistCorrectionsAsync(context, correctionsSnapshot)
    }

    private fun notificationKey(packageName: String, title: String, text: String): String {
        val normTitle = title.trim().replace(WHITESPACE_REGEX, " ")
        val normText = text.trim().replace(WHITESPACE_REGEX, " ")
        return "${packageName.trim()}|$normTitle|$normText"
    }

    private fun writeAtomic(dir: File, filename: String, content: String) {
        val target = File(dir, filename)
        val tmp = File(dir, "$filename.tmp")
        tmp.writeText(content)
        if (!tmp.renameTo(target)) {
            target.writeText(content)
            tmp.delete()
        }
    }

    private fun persistHistoryAsync(context: Context, records: List<NotificationRecord>) {
        ioExecutor.execute {
            try {
                val jsonArray = JSONArray()
                for (r in records) {
                    jsonArray.put(
                        JSONObject().apply {
                            put("id", r.id)
                            put("timestamp", r.timestamp)
                            put("package", r.packageName)
                            put("app_name", r.appName)
                            put("title", r.title)
                            put("text", r.text)
                            put("channel_id", r.channelId)
                            put("is_blocked", r.isBlocked)
                            put("is_user_overridden", r.isUserOverridden)
                            r.userOverrideLabel?.let { put("user_override_label", it) }
                        }
                    )
                }
                writeAtomic(context.filesDir, HISTORY_FILE, jsonArray.toString())
            } catch (e: Exception) {
                Log.e(TAG, "Error persisting notification history: ${e.message}")
            }
        }
    }

    private fun loadNotificationHistory(context: Context) {
        try {
            val file = File(context.filesDir, HISTORY_FILE)
            if (!file.exists()) return
            val jsonArray = JSONArray(file.readText())
            val deduped = LinkedHashMap<String, NotificationRecord>()
            for (i in 0 until jsonArray.length()) {
                val obj = jsonArray.getJSONObject(i)
                val pkg = obj.optString("package", "")
                val title = obj.optString("title", "")
                val text = obj.optString("text", "")
                if (pkg.isBlank() || (title.isBlank() && text.isBlank())) continue

                val record = NotificationRecord(
                    id = obj.optString("id", UUID.randomUUID().toString()),
                    timestamp = obj.optLong("timestamp", System.currentTimeMillis()),
                    packageName = pkg,
                    appName = obj.optString("app_name", pkg),
                    title = title,
                    text = text,
                    channelId = obj.optString("channel_id", ""),
                    isBlocked = obj.optBoolean("is_blocked", false),
                    isUserOverridden = obj.optBoolean("is_user_overridden", false),
                    userOverrideLabel = if (obj.has("user_override_label") && !obj.isNull("user_override_label")) {
                        obj.optInt("user_override_label")
                    } else {
                        null
                    }
                )
                val key = notificationKey(record.packageName, record.title, record.text)
                val existing = deduped[key]
                if (existing == null || record.timestamp > existing.timestamp) {
                    deduped[key] = record
                }
            }
            _notifications.value = deduped.values.sortedByDescending { it.timestamp }
        } catch (e: Exception) {
            Log.e(TAG, "Failed loading notification history: ${e.message}")
        }
    }

    private fun persistCorrectionsAsync(context: Context, corrections: List<UserCorrection>) {
        ioExecutor.execute {
            try {
                val jsonArray = JSONArray()
                for (c in corrections) {
                    jsonArray.put(
                        JSONObject().apply {
                            put("title", c.title)
                            put("text", c.text)
                            put("package", c.packageName)
                            put("original_label", c.originalLabel)
                            put("corrected_label", c.correctedLabel)
                            put("timestamp", c.timestamp)
                        }
                    )
                }
                val data = jsonArray.toString(2)
                writeAtomic(context.filesDir, CORRECTIONS_FILE, data)
                context.getExternalFilesDir(null)?.let { File(it, CORRECTIONS_FILE).writeText(data) }
                @Suppress("DEPRECATION")
                val downloadDir = Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS)
                if (downloadDir != null && downloadDir.exists()) {
                    File(downloadDir, DOWNLOADS_CORRECTIONS_FILE).writeText(data)
                }
            } catch (e: Exception) {
                Log.e(TAG, "Error exporting user corrections: ${e.message}")
            }
        }
    }

    private fun loadUserCorrections(context: Context) {
        try {
            val file = File(context.filesDir, CORRECTIONS_FILE)
            if (!file.exists()) return
            val jsonArray = JSONArray(file.readText())
            userCorrections.clear()
            for (i in 0 until jsonArray.length()) {
                val obj = jsonArray.getJSONObject(i)
                userCorrections.add(
                    UserCorrection(
                        title = obj.getString("title"),
                        text = obj.getString("text"),
                        packageName = obj.getString("package"),
                        originalLabel = obj.getInt("original_label"),
                        correctedLabel = obj.getInt("corrected_label"),
                        timestamp = obj.optLong("timestamp", System.currentTimeMillis())
                    )
                )
            }
        } catch (e: Exception) {
            Log.e(TAG, "Failed loading user corrections: ${e.message}")
        }
    }
}
