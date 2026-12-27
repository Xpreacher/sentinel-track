package com.xpreacher.sentineltrack

import android.Manifest
import android.app.Activity
import android.content.Context
import android.graphics.Color
import android.os.Bundle
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import android.widget.Toast
import androidx.core.app.ActivityCompat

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
            text = "Enter your codes from the SentinelTrack dashboard. Once activated, this app reports GPS location on boot and responds to 'LOCATE <6-digit-code>' SMS commands."
            textSize = 14f
            setTextColor(Color.parseColor("#94A3B8"))
            setPadding(0, 12, 0, 32)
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

        val activateBtn = Button(this).apply {
            text = "Save & Activate Anti-Theft Protection"
            setBackgroundColor(Color.parseColor("#0284C7"))
            setTextColor(Color.WHITE)
            setOnClickListener {
                ActivityCompat.requestPermissions(
                    this@MainActivity,
                    arrayOf(
                        Manifest.permission.ACCESS_FINE_LOCATION,
                        Manifest.permission.ACCESS_COARSE_LOCATION,
                        Manifest.permission.RECEIVE_SMS,
                        Manifest.permission.SEND_SMS
                    ),
                    101
                )
                prefs.edit()
                    .putString("server_url", serverInput.text.toString().trim())
                    .putString("recovery_code", codeInput.text.toString().trim())
                    .putString("device_token", tokenInput.text.toString().trim())
                    .apply()
                LocationReporter.reportNow(this@MainActivity)
                Toast.makeText(this@MainActivity, "SentinelTrack Activated & Test Ping Sent!", Toast.LENGTH_LONG).show()
            }
        }

        val testPingBtn = Button(this).apply {
            text = "Send Manual GPS Check-In Now"
            setBackgroundColor(Color.parseColor("#16A34A"))
            setTextColor(Color.WHITE)
            setOnClickListener {
                LocationReporter.reportNow(this@MainActivity)
                Toast.makeText(this@MainActivity, "Sending GPS ping...", Toast.LENGTH_SHORT).show()
            }
        }

        layout.addView(title)
        layout.addView(subtitle)
        layout.addView(serverInput)
        layout.addView(codeInput)
        layout.addView(tokenInput)
        layout.addView(activateBtn)
        layout.addView(testPingBtn)
        root.addView(layout)
        setContentView(root)
    }
}
