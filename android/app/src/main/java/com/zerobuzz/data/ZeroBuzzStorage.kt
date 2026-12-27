package com.zerobuzz.data

import android.content.Context
import android.content.SharedPreferences
import android.util.Log
import com.zerobuzz.ml.SemanticClassifier
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow

/**
 * Facade coordinating engine preferences, app whitelist, and notification history.
 */
object ZeroBuzzStorage {

    private const val TAG = "ZeroBuzzStorage"
    private const val PREFS_NAME = "zerobuzz_prefs"
    private const val KEY_ENGINE_ENABLED = "engine_enabled"
    private const val KEY_MODEL_SIGNATURE = "model_signature"

    private val lock = Any()
    private val historyRepo = NotificationRepository(lock)
    private lateinit var whitelistRepo: WhitelistRepository
    private lateinit var prefs: SharedPreferences

    private val _engineEnabled = MutableStateFlow(true)
    val engineEnabled: StateFlow<Boolean> = _engineEnabled.asStateFlow()

    val notifications: StateFlow<List<NotificationRecord>> = historyRepo.notifications
    val installedApps: StateFlow<List<AppItem>>
        get() = whitelistRepo.installedApps

    @Volatile
    private var appContext: Context? = null

    fun init(context: Context) {
        synchronized(lock) {
            if (appContext != null) return
            val ctx = context.applicationContext
            appContext = ctx
            prefs = ctx.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
            whitelistRepo = WhitelistRepository(prefs, lock)

            _engineEnabled.value = prefs.getBoolean(KEY_ENGINE_ENABLED, true)

            val savedSignature = prefs.getString(KEY_MODEL_SIGNATURE, null)
            val currentSignature = SemanticClassifier.MODEL_SIGNATURE
            historyRepo.load(ctx)
            if (savedSignature != currentSignature) {
                Log.i(TAG, "Loaded model $currentSignature")
                prefs.edit().putString(KEY_MODEL_SIGNATURE, currentSignature).apply()
            }

            whitelistRepo.load(ctx)
        }
    }

    fun isEngineEnabled(): Boolean = _engineEnabled.value

    fun setEngineEnabled(enabled: Boolean) {
        _engineEnabled.value = enabled
        prefs.edit().putBoolean(KEY_ENGINE_ENABLED, enabled).apply()
    }

    fun isWhitelisted(pkg: String): Boolean = whitelistRepo.isWhitelisted(pkg)

    fun setWhitelisted(pkg: String, whitelisted: Boolean) = whitelistRepo.setWhitelisted(pkg, whitelisted)

    fun recordNotification(record: NotificationRecord) {
        val ctx = appContext ?: return
        historyRepo.recordNotification(ctx, record)
    }

    fun toggleNotificationPreference(id: String) {
        val ctx = appContext ?: return
        historyRepo.togglePreference(ctx, id)
    }
}
