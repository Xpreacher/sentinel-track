package com.xpreacher.sentineltrack

import android.Manifest
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.telephony.SmsManager
import android.telephony.SubscriptionManager
import android.telephony.TelephonyManager
import androidx.core.content.ContextCompat

class SimSwapReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action != "android.intent.action.SIM_STATE_CHANGED") return
        val state = intent.getStringExtra("ss") ?: return
        if (state != "LOADED" && state != "READY") return

        val prefs = context.getSharedPreferences("sentinel_track", Context.MODE_PRIVATE)
        val baselineSim = prefs.getString("baseline_sim", "") ?: ""
        val emergencyContact = prefs.getString("emergency_contact", "") ?: ""
        val recoveryCode = prefs.getString("recovery_code", "") ?: ""
        if (baselineSim.isEmpty() || emergencyContact.isEmpty()) return

        val currentSim = getCurrentSimFingerprint(context)
        if (currentSim.isNotEmpty() && currentSim != "NO_SIM" && currentSim != baselineSim) {
            val lastAlertedSim = prefs.getString("last_alerted_sim", "") ?: ""
            if (currentSim == lastAlertedSim) return

            prefs.edit().putString("last_alerted_sim", currentSim).apply()
            val loc = LocationReporter.getBestLastLocation(context)
            val mapLink = if (loc != null) {
                "https://www.google.com/maps?q=${loc.latitude},${loc.longitude}"
            } else {
                "GPS pending - check dashboard code $recoveryCode"
            }
            val msg = "SentinelTrack SIM SWAP ALERT! New SIM detected ($currentSim). Location: $mapLink"
            @Suppress("DEPRECATION")
            SmsManager.getDefault().sendTextMessage(emergencyContact, null, msg, null, null)
            LocationReporter.reportNow(context)
        }
    }

    companion object {
        fun getCurrentSimFingerprint(context: Context): String {
            if (ContextCompat.checkSelfPermission(context, Manifest.permission.READ_PHONE_STATE) != PackageManager.PERMISSION_GRANTED) {
                return "NO_PERM"
            }
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.LOLLIPOP_MR1) {
                val sm = context.getSystemService(Context.TELEPHONY_SUBSCRIPTION_SERVICE) as SubscriptionManager
                @Suppress("MissingPermission")
                val list = sm.activeSubscriptionInfoList
                if (!list.isNullOrEmpty()) {
                    return list.joinToString("|") { "${it.subscriptionId}-${it.carrierName}-${it.iccId ?: ""}" }
                }
            }
            val tm = context.getSystemService(Context.TELEPHONY_SERVICE) as TelephonyManager
            val operator = tm.simOperator ?: ""
            return if (operator.isNotEmpty()) operator else "NO_SIM"
        }
    }
}
