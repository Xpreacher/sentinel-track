package com.xpreacher.sentineltrack

import android.accessibilityservice.AccessibilityService
import android.content.Context
import android.view.accessibility.AccessibilityEvent

class PowerMenuGuardService : AccessibilityService() {
    override fun onAccessibilityEvent(event: AccessibilityEvent?) {
        val prefs = getSharedPreferences("sentinel_track", Context.MODE_PRIVATE)
        val guardEnabled = prefs.getBoolean("power_guard_active", true)
        if (!guardEnabled || event == null) return

        val cls = event.className?.toString() ?: ""
        val text = event.text?.joinToString(" ")?.lowercase() ?: ""
        if (cls.contains("GlobalActions", ignoreCase = true) ||
            text.contains("power off") ||
            text.contains("restart")
        ) {
            performGlobalAction(GLOBAL_ACTION_BACK)
            performGlobalAction(GLOBAL_ACTION_HOME)
            LocationReporter.reportNow(this)
        }
    }

    override fun onInterrupt() {}
}
