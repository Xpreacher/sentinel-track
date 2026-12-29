package com.xpreacher.sentineltrack

import android.Manifest
import android.app.Activity
import android.app.admin.DevicePolicyManager
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.graphics.Color
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.PowerManager
import android.provider.Settings
import android.telephony.SubscriptionManager
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import android.widget.Toast
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat

class MainActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val prefs = getSharedPreferences("sentinel_track", Context.MODE_PRIVATE)
        val root = ScrollView(this).apply { setBackgroundColor(Color.parseColor("#0F172A")) }
        val layout = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(48, 64, 48, 64)
        }

        val title = TextView(this).apply {
            text = "SentinelTrack Protection"
            textSize = 24f
            setTextColor(Color.parseColor("#38BDF8"))
        }
        val subtitle = TextView(this).apply {
            text = "Complete all steps below to lock down anti-theft tracking, SIM-swap alerts, and uninstall protection."
            textSize = 14f
            setTextColor(Color.parseColor("#94A3B8"))
            setPadding(0, 12, 0, 28)
        }

        fun makeInput(hintText: String, initial: String): EditText {
            return EditText(this).apply {
                hint = hintText
                setText(initial)
                setTextColor(Color.WHITE)
                setHintTextColor(Color.parseColor("#64748B"))
                setBackgroundColor(Color.parseColor("#1E293B"))
                setPadding(28, 28, 28, 28)
            }
        }

        val serverInput = makeInput("Server URL (e.g. http://192.168.1.5:8090)", prefs.getString("server_url", "") ?: "")
        val codeInput = makeInput("6-Digit Recovery Code", prefs.getString("recovery_code", "") ?: "")
        val tokenInput = makeInput("Android App Token", prefs.getString("device_token", "") ?: "")
        val emergencyInput = makeInput("Trusted Emergency Phone (for SIM Swap SMS)", prefs.getString("emergency_contact", "") ?: "")

        val permBtn = Button(this).apply {
            text = "Step 1: Grant Core Permissions (GPS, SMS, SIM)"
            setBackgroundColor(Color.parseColor("#334155"))
            setTextColor(Color.WHITE)
            setOnClickListener {
                ActivityCompat.requestPermissions(
                    this@MainActivity,
                    arrayOf(
                        Manifest.permission.ACCESS_FINE_LOCATION,
                        Manifest.permission.ACCESS_COARSE_LOCATION,
                        Manifest.permission.RECEIVE_SMS,
                        Manifest.permission.SEND_SMS,
                        Manifest.permission.READ_PHONE_STATE
                    ),
                    101
                )
            }
        }

        val bgLocBtn = Button(this).apply {
            text = "Step 2: Allow Background Location (All the Time)"
            setBackgroundColor(Color.parseColor("#334155"))
            setTextColor(Color.WHITE)
            setOnClickListener {
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                    ActivityCompat.requestPermissions(
                        this@MainActivity,
                        arrayOf(Manifest.permission.ACCESS_BACKGROUND_LOCATION),
                        102
                    )
                } else {
                    Toast.makeText(this@MainActivity, "Background location already covered on this Android version.", Toast.LENGTH_SHORT).show()
                }
            }
        }

        val batteryBtn = Button(this).apply {
            text = "Step 3: Disable Battery Optimization"
            setBackgroundColor(Color.parseColor("#334155"))
            setTextColor(Color.WHITE)
            setOnClickListener {
                val pm = getSystemService(Context.POWER_SERVICE) as PowerManager
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M && !pm.isIgnoringBatteryOptimizations(packageName)) {
                    val intent = Intent(Settings.ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS).apply {
                        data = Uri.parse("package:$packageName")
                    }
                    startActivity(intent)
                } else {
                    Toast.makeText(this@MainActivity, "Battery optimization already disabled!", Toast.LENGTH_SHORT).show()
                }
            }
        }

        val adminBtn = Button(this).apply {
            text = "Step 4: Enable Uninstall Protection (Device Admin)"
            setBackgroundColor(Color.parseColor("#B45309"))
            setTextColor(Color.WHITE)
            setOnClickListener {
                val compName = ComponentName(this@MainActivity, SentinelDeviceAdminReceiver::class.java)
                val dpm = getSystemService(Context.DEVICE_POLICY_SERVICE) as DevicePolicyManager
                if (!dpm.isAdminActive(compName)) {
                    val intent = Intent(DevicePolicyManager.ACTION_ADD_DEVICE_ADMIN).apply {
                        putExtra(DevicePolicyManager.EXTRA_DEVICE_ADMIN, compName)
                        putExtra(DevicePolicyManager.EXTRA_ADD_EXPLANATION, "Prevents thieves from uninstalling SentinelTrack without your authorization.")
                    }
                    startActivity(intent)
                } else {
                    Toast.makeText(this@MainActivity, "Uninstall Protection is already active!", Toast.LENGTH_SHORT).show()
                }
            }
        }

        val activateBtn = Button(this).apply {
            text = "Step 5: Save Config, Lock SIM ID & Activate"
            setBackgroundColor(Color.parseColor("#0284C7"))
            setTextColor(Color.WHITE)
            setOnClickListener {
                val simBaseline = SimSwapReceiver.getCurrentSimFingerprint(this@MainActivity)
                prefs.edit()
                    .putString("server_url", serverInput.text.toString().trim())
                    .putString("recovery_code", codeInput.text.toString().trim())
                    .putString("device_token", tokenInput.text.toString().trim())
                    .putString("emergency_contact", emergencyInput.text.toString().trim())
                    .putString("baseline_sim", simBaseline)
                    .apply()
                LocationReporter.reportNow(this@MainActivity)
                CheckinWorker.schedule(this@MainActivity)
                Toast.makeText(this@MainActivity, "Activated! SIM baseline saved ($simBaseline).", Toast.LENGTH_LONG).show()
            }
        }

        val testPingBtn = Button(this).apply {
            text = "Send Manual GPS Check-In Now"
            setBackgroundColor(Color.parseColor("#16A34A"))
            setTextColor(Color.WHITE)
            setOnClickListener {
                LocationReporter.reportNow(this@MainActivity)
                CheckinWorker.schedule(this@MainActivity)
                Toast.makeText(this@MainActivity, "Sending GPS ping...", Toast.LENGTH_SHORT).show()
}
}
listOf(title, subtitle, serverInput, codeInput, tokenInput, emergencyInput, permBtn, bgLocBtn, batteryBtn, adminBtn, activateBtn, testPingBtn)
.forEach { layout.addView(it) }
root.addView(layout)
setContentView(root)
}
}

