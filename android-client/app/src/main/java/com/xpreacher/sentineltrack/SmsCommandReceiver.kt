package com.xpreacher.sentineltrack

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.provider.Telephony
import android.telephony.SmsManager

class SmsCommandReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action != Telephony.Sms.Intents.SMS_RECEIVED_ACTION) return
        val prefs = context.getSharedPreferences("sentinel_track", Context.MODE_PRIVATE)
        val savedCode = prefs.getString("recovery_code", "") ?: return
        if (savedCode.isEmpty()) return

        for (sms in Telephony.Sms.Intents.getMessagesFromIntent(intent)) {
            val body = sms.messageBody.trim()
            val sender = sms.originatingAddress ?: continue
            if (body.equals("LOCATE $savedCode", ignoreCase = true)) {
                val loc = LocationReporter.getBestLastLocation(context)
                val reply = if (loc != null) {
                    "SentinelTrack Alert: Phone located at https://google.com{loc.latitude},${loc.longitude}"
                } else {
                    "SentinelTrack Alert: Phone is ON, waiting for GPS fix. Check web dashboard with code $savedCode."
                }
                @Suppress("DEPRECATION")
                SmsManager.getDefault().sendTextMessage(sender, null, reply, null, null)
                LocationReporter.reportNow(context)
            }
        }
    }
}

