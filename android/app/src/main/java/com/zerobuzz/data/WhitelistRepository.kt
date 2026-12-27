package com.zerobuzz.data

import android.content.Context
import android.content.Intent
import android.content.SharedPreferences
import android.util.Log
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow

/**
 * Manages the per-app passthrough whitelist and installed launcher app catalog.
 */
internal class WhitelistRepository(
    private val prefs: SharedPreferences,
    private val lock: Any
) {
    companion object {
        private const val TAG = "WhitelistRepository"
        private const val KEY_WHITELIST = "whitelisted_packages"

        private val DEFAULT_WHITELIST = setOf(
            "com.whatsapp",
            "com.Slack",
            "org.telegram.messenger",
            "com.google.android.talk",
            "com.discord",
            "com.samsung.android.messaging",
            "com.google.android.apps.messaging",
            "com.google.android.dialer",
            "com.samsung.android.incallui",
            "com.google.android.deskclock",
            "com.sec.android.app.clockpackage",
            "com.google.android.calendar",
            "com.samsung.android.calendar"
        )

        private val ESSENTIAL_SYSTEM_PACKAGES = listOf(
            "com.google.android.apps.messaging",
            "com.samsung.android.messaging",
            "com.google.android.dialer",
            "com.sec.android.app.clockpackage",
            "com.google.android.deskclock"
        )
    }

    private val whitelistedPackages = mutableSetOf<String>()
    private val _installedApps = MutableStateFlow<List<AppItem>>(emptyList())
    val installedApps: StateFlow<List<AppItem>> = _installedApps.asStateFlow()

    fun load(context: Context) {
        val saved = prefs.getStringSet(KEY_WHITELIST, null)
        if (saved != null) {
            whitelistedPackages.addAll(saved)
        } else {
            whitelistedPackages.addAll(DEFAULT_WHITELIST)
            saveWhitelist()
        }
        loadInstalledApps(context)
    }

    fun isWhitelisted(pkg: String): Boolean {
        synchronized(lock) {
            return whitelistedPackages.contains(pkg)
        }
    }

    fun setWhitelisted(pkg: String, whitelisted: Boolean) {
        synchronized(lock) {
            if (whitelisted) whitelistedPackages.add(pkg) else whitelistedPackages.remove(pkg)
            saveWhitelist()
            _installedApps.value = _installedApps.value.map {
                if (it.packageName == pkg) it.copy(isWhitelisted = whitelisted) else it
            }
        }
    }

    private fun saveWhitelist() {
        prefs.edit().putStringSet(KEY_WHITELIST, HashSet(whitelistedPackages)).apply()
    }

    private fun loadInstalledApps(context: Context) {
        try {
            val pm = context.packageManager
            val mainIntent = Intent(Intent.ACTION_MAIN, null).apply {
                addCategory(Intent.CATEGORY_LAUNCHER)
            }
            val resolveInfos = pm.queryIntentActivities(mainIntent, 0)
            val seenPackages = mutableSetOf<String>()
            val apps = mutableListOf<AppItem>()

            for (info in resolveInfos) {
                val pkg = info.activityInfo.packageName
                if (pkg == context.packageName || !seenPackages.add(pkg)) continue
                apps.add(AppItem(pkg, info.loadLabel(pm).toString(), info.loadIcon(pm), isWhitelisted(pkg)))
            }

            for (sp in ESSENTIAL_SYSTEM_PACKAGES) {
                if (!seenPackages.contains(sp)) {
                    try {
                        val appInfo = pm.getApplicationInfo(sp, 0)
                        apps.add(
                            AppItem(
                                sp,
                                pm.getApplicationLabel(appInfo).toString(),
                                pm.getApplicationIcon(appInfo),
                                isWhitelisted(sp)
                            )
                        )
                        seenPackages.add(sp)
                    } catch (_: Exception) {
                    }
                }
            }

            apps.sortWith(compareByDescending<AppItem> { it.isWhitelisted }.thenBy { it.appName.lowercase() })
            _installedApps.value = apps
        } catch (e: Exception) {
            Log.e(TAG, "Failed loading installed apps: ${e.message}")
        }
    }
}
