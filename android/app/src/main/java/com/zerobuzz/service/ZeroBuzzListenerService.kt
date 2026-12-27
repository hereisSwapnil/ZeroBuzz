package com.zerobuzz.service

import android.app.Notification
import android.service.notification.NotificationListenerService
import android.service.notification.StatusBarNotification
import android.util.Log
import com.zerobuzz.data.NotificationRecord
import com.zerobuzz.data.ZeroBuzzStorage
import com.zerobuzz.ml.SemanticClassifier
import java.util.concurrent.ConcurrentHashMap

class ZeroBuzzListenerService : NotificationListenerService() {

    companion object {
        private const val TAG = "ZeroBuzz"
    }

    private val appNameCache = ConcurrentHashMap<String, String>()

    override fun onCreate() {
        super.onCreate()
        ZeroBuzzStorage.init(applicationContext)
        Log.i(TAG, "ZeroBuzz Listener Service initialized.")
    }

    override fun onNotificationPosted(sbn: StatusBarNotification?) {
        if (sbn == null) return

        val pkg = sbn.packageName ?: return
        if (pkg == packageName) return
        if (!ZeroBuzzStorage.isEngineEnabled()) return

        // 1. Check User Whitelist first before any extras parsing or PackageManager IPC
        if (ZeroBuzzStorage.isWhitelisted(pkg)) {
            return
        }

        val notification = sbn.notification ?: return
        val extras = notification.extras ?: return

        val title = extras.getCharSequence(Notification.EXTRA_TITLE)?.toString() ?: ""
        val text = extras.getCharSequence(Notification.EXTRA_BIG_TEXT)?.toString()
            ?: extras.getCharSequence(Notification.EXTRA_TEXT)?.toString()
            ?: ""
        val channel = notification.channelId ?: ""

        // Skip empty notifications (progress bars, background state tokens)
        if (title.isBlank() && text.isBlank()) return

        // 2. Classify immediately using the trained model and cancel BEFORE any IPC or storage work
        val result = SemanticClassifier.classify(title, text)
        val shouldSilence = result.isPromoSpam

        if (shouldSilence) {
            cancelNotification(sbn.key)
        }

        val appName = resolveAppName(pkg)
        if (shouldSilence) {
            Log.i(TAG, "🚫 SILENCED Promotional Broadcast: [$appName] '$title' (p=${result.probability})")
        } else {
            Log.d(TAG, "✅ DELIVERED Legitimate Update: [$appName] '$title'")
        }

        // 3. Record into Activity history after actioning the notification
        val record = NotificationRecord(
            packageName = pkg,
            appName = appName,
            title = title,
            text = text,
            channelId = channel,
            isBlocked = shouldSilence
        )
        ZeroBuzzStorage.recordNotification(record)
    }

    private fun resolveAppName(pkg: String): String {
        return appNameCache.getOrPut(pkg) {
            try {
                val pm = packageManager
                val info = pm.getApplicationInfo(pkg, 0)
                pm.getApplicationLabel(info).toString()
            } catch (_: Exception) {
                pkg
            }
        }
    }
}
