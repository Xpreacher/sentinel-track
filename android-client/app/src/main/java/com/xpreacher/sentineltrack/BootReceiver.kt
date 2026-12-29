package com.xpreacher.sentineltrack

import android.Manifest
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.location.Location
import android.location.LocationManager
import android.os.BatteryManager
import androidx.core.content.ContextCompat
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL
import kotlin.concurrent.thread

class BootReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action == Intent.ACTION_BOOT_COMPLETED ||
            intent.action == Intent.ACTION_LOCKED_BOOT_COMPLETED
        ) {
            LocationReporter.reportNow(context)
            CheckinWorker.schedule(context)
        }
    }
}

object LocationReporter {
    fun getBestLastLocation(context: Context): Location? {
        val fine = ContextCompat.checkSelfPermission(context, Manifest.permission.ACCESS_FINE_LOCATION)
        val coarse = ContextCompat.checkSelfPermission(context, Manifest.permission.ACCESS_COARSE_LOCATION)
        if (fine != PackageManager.PERMISSION_GRANTED && coarse != PackageManager.PERMISSION_GRANTED) {
            return null
        }
        val lm = context.getSystemService(Context.LOCATION_SERVICE) as LocationManager
        val providers = lm.getProviders(true)
        var best: Location? = null
        for (provider in providers) {
            val loc = lm.getLastKnownLocation(provider) ?: continue
            if (best == null || loc.accuracy < best.accuracy) {
                best = loc
            }
        }
        return best
    }

    fun reportNow(context: Context) {
        val prefs = context.getSharedPreferences("sentinel_track", Context.MODE_PRIVATE)
        val serverUrl = prefs.getString("server_url", "")?.trimEnd('/') ?: return
        val deviceToken = prefs.getString("device_token", "") ?: return
        if (serverUrl.isEmpty() || deviceToken.isEmpty()) return

        thread {
            try {
                val loc = getBestLastLocation(context) ?: return@thread
                val bm = context.getSystemService(Context.BATTERY_SERVICE) as BatteryManager
                val battery = bm.getIntProperty(BatteryManager.BATTERY_PROPERTY_CAPACITY)

                val payload = JSONObject().apply {
                    put("device_token", deviceToken)
                    put("latitude", loc.latitude)
                    put("longitude", loc.longitude)
                    put("battery_pct", battery)
                    put("network_info", "Android Mobile/Wi-Fi")
                }

                val conn = (URL("$serverUrl/api/checkin").openConnection() as HttpURLConnection).apply {
                    requestMethod = "POST"
                    setRequestProperty("Content-Type", "application/json; charset=utf-8")
                    doOutput = true
                    connectTimeout = 8000
                    readTimeout = 8000
                }
                conn.outputStream.use { it.write(payload.toString().toByteArray(Charsets.UTF_8)) }
                conn.responseCode
                conn.disconnect()
            } catch (_: Exception) {
                // Will retry on next network/boot event
            }
        }
    }
}

