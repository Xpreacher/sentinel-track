package com.xpreacher.sentineltrack

import android.Manifest
import android.app.Activity
import android.app.admin.DevicePolicyManager
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.PowerManager
import android.provider.Settings
import android.text.InputType
import android.view.Gravity
import android.view.View
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import android.widget.Toast
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat

class MainActivity : Activity() {
    private lateinit var statusCore: TextView
    private lateinit var statusBg: TextView
    private lateinit var statusBattery: TextView
    private lateinit var statusAdmin: TextView
    private var autoFlowStarted = false

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val prefs = getSharedPreferences("sentinel_track", Context.MODE_PRIVATE)

        val root = ScrollView(this).apply {
            setBackgroundColor(Color.parseColor("#0B1120"))
            isFillViewport = true
        }

        val container = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(48, 56, 48, 56)
        }

        fun dp(v: Int): Int = (v * resources.displayMetrics.density).toInt()

        fun roundedBox(bgHex: String, strokeHex: String? = null, radiusDp: Int = 16): GradientDrawable {
            return GradientDrawable().apply {
                setColor(Color.parseColor(bgHex))
                cornerRadius = dp(radiusDp).toFloat()
                if (strokeHex != null) setStroke(dp(1), Color.parseColor(strokeHex))
            }
        }

        // Header
        val header = TextView(this).apply {
            text = "SentinelTrack"
            textSize = 26f
            typeface = Typeface.DEFAULT_BOLD
            setTextColor(Color.parseColor("#F8FAFC"))
        }
        val tagline = TextView(this).apply {
            text = "Anti-theft recovery, SIM-swap detection & remote GPS"
            textSize = 13f
            setTextColor(Color.parseColor("#94A3B8"))
            setPadding(0, dp(4), 0, dp(20))
        }
        container.addView(header)
        container.addView(tagline)

        // Card 1: Live Security Checklist
        val statusCard = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            background = roundedBox("#131C31", "#1E293B", 18)
            setPadding(dp(18), dp(16), dp(18), dp(16))
            layoutParams = LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT
            ).apply { bottomMargin = dp(18) }
        }

        val statusHeader = TextView(this).apply {
            text = "SECURITY PERMISSIONS"
            textSize = 11f
            typeface = Typeface.DEFAULT_BOLD
            setTextColor(Color.parseColor("#38BDF8"))
            setPadding(0, 0, 0, dp(10))
        }
        statusCard.addView(statusHeader)

        fun makeStatusRow(label: String): TextView {
            return TextView(this).apply {
                text = "●  $label"
                textSize = 13f
                setTextColor(Color.parseColor("#CBD5E1"))
                setPadding(0, dp(4), 0, dp(4))
            }
        }

        statusCore = makeStatusRow("GPS, SMS & SIM Access")
        statusBg = makeStatusRow("Background Location (All the time)")
        statusBattery = makeStatusRow("Unrestricted Background Battery")
        statusAdmin = makeStatusRow("Uninstall Protection (Device Admin)")

        listOf(statusCore, statusBg, statusBattery, statusAdmin).forEach { statusCard.addView(it) }

        val fixPermsLink = TextView(this).apply {
            text = "Grant Missing Permissions →"
            textSize = 13f
            typeface = Typeface.DEFAULT_BOLD
            setTextColor(Color.parseColor("#38BDF8"))
            setPadding(0, dp(10), 0, 0)
            setOnClickListener { runNextMissingPermission(force = true) }
        }
        statusCard.addView(fixPermsLink)
        container.addView(statusCard)

        // Card 2: Device Pairing Form
        val formCard = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            background = roundedBox("#131C31", "#1E293B", 18)
            setPadding(dp(18), dp(18), dp(18), dp(18))
            layoutParams = LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT
            ).apply { bottomMargin = dp(20) }
        }

        fun makeField(labelText: String, hintText: String, initial: String, inputTypeFlag: Int = InputType.TYPE_CLASS_TEXT): EditText {
            val lbl = TextView(this).apply {
                text = labelText
                textSize = 12f
                typeface = Typeface.DEFAULT_BOLD
                setTextColor(Color.parseColor("#94A3B8"))
                setPadding(0, dp(4), 0, dp(6))
            }
            formCard.addView(lbl)

            return EditText(this).apply {
                hint = hintText
                setText(initial)
                inputType = inputTypeFlag
                textSize = 14f
                setTextColor(Color.parseColor("#F8FAFC"))
                setHintTextColor(Color.parseColor("#475569"))
                background = roundedBox("#0B1120", "#334155", 12)
                setPadding(dp(14), dp(12), dp(14), dp(12))
                layoutParams = LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.MATCH_PARENT,
                    LinearLayout.LayoutParams.WRAP_CONTENT
                ).apply { bottomMargin = dp(12) }
            }.also { formCard.addView(it) }
        }

        val serverInput = makeField("Server URL", "http://192.168.1.5:8090", prefs.getString("server_url", "") ?: "", InputType.TYPE_TEXT_VARIATION_URI)
        val codeInput = makeField("6-Digit Recovery Code", "e.g. 482910", prefs.getString("recovery_code", "") ?: "", InputType.TYPE_CLASS_NUMBER)
        val tokenInput = makeField("Android App Token", "Paste token from dashboard", prefs.getString("device_token", "") ?: "")
        val emergencyInput = makeField("Emergency Phone (SIM Swap SMS)", "e.g. 08113449550", prefs.getString("emergency_contact", "") ?: "", InputType.TYPE_CLASS_PHONE)

        container.addView(formCard)

        // Primary Save & Activate Button
        val activateBtn = Button(this).apply {
            text = "Save & Activate Protection"
            textSize = 15f
            isAllCaps = false
            typeface = Typeface.DEFAULT_BOLD
            setTextColor(Color.WHITE)
            background = roundedBox("#0284C7", null, 14)
            setPadding(dp(16), dp(14), dp(16), dp(14))
            layoutParams = LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT
            ).apply { bottomMargin = dp(12) }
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
                Toast.makeText(this@MainActivity, "Protection active! SIM locked & GPS ping sent.", Toast.LENGTH_LONG).show()
            }
        }

        val testPingBtn = Button(this).apply {
            text = "Send Live GPS Ping Now"
            textSize = 14f
            isAllCaps = false
            typeface = Typeface.DEFAULT_BOLD
            setTextColor(Color.parseColor("#38BDF8"))
            background = roundedBox("#131C31", "#0284C7", 14)
setPadding(dp(16), dp(12), dp(16), dp(12))
layoutParams = LinearLayout.LayoutParams(
LinearLayout.LayoutParams.MATCH_PARENT,
LinearLayout.LayoutParams.WRAP_CONTENT
)
setOnClickListener {
LocationReporter.reportNow(this@MainActivity)
Toast.makeText(this@MainActivity, "Sending live GPS coordinates...", Toast.LENGTH_SHORT).show()
}
}
container.addView(activateBtn)
container.addView(testPingBtn)
root.addView(container)
setContentView(root)
}
override fun onResume() {
super.onResume()
refreshStatusBadges()
if (!autoFlowStarted) {
autoFlowStarted = true
runNextMissingPermission(force = false)
}
}
override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<out String>, grantResults: IntArray) {
super.onRequestPermissionsResult(requestCode, permissions, grantResults)
refreshStatusBadges()
// Automatically advance to the next required permission prompt
runNextMissingPermission(force = false)
}
private fun hasCorePermissions(): Boolean {
val perms = arrayOf(
Manifest.permission.ACCESS_FINE_LOCATION,
Manifest.permission.RECEIVE_SMS,
Manifest.permission.SEND_SMS,
Manifest.permission.READ_PHONE_STATE
)
return perms.all { ContextCompat.checkSelfPermission(this, it) == PackageManager.PERMISSION_GRANTED }
}
private fun hasBackgroundLocation(): Boolean {
return if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
ContextCompat.checkSelfPermission(this, Manifest.permission.ACCESS_BACKGROUND_LOCATION) == PackageManager.PERMISSION_GRANTED
} else true
}
private fun isBatteryUnrestricted(): Boolean {
val pm = getSystemService(Context.POWER_SERVICE) as PowerManager
return Build.VERSION.SDK_INT < Build.VERSION_CODES.M || pm.isIgnoringBatteryOptimizations(packageName)
}
private fun isDeviceAdminEnabled(): Boolean {
val compName = ComponentName(this, SentinelDeviceAdminReceiver::class.java)
val dpm = getSystemService(Context.DEVICE_POLICY_SERVICE) as DevicePolicyManager
return dpm.isAdminActive(compName)
}
private fun refreshStatusBadges() {
fun styleBadge(tv: TextView, ok: Boolean, label: String) {
tv.text = if (ok) "✓  $label" else "○  $label (Tap above to enable)"
tv.setTextColor(Color.parseColor(if (ok) "#4ADE80" else "#FBBF24"))
}
styleBadge(statusCore, hasCorePermissions(), "GPS, SMS & SIM Access")
styleBadge(statusBg, hasBackgroundLocation(), "Background Location (All the time)")
styleBadge(statusBattery, isBatteryUnrestricted(), "Unrestricted Background Battery")
styleBadge(statusAdmin, isDeviceAdminEnabled(), "Uninstall Protection (Device Admin)")
}
private fun runNextMissingPermission(force: Boolean) {
if (!hasCorePermissions()) {
ActivityCompat.requestPermissions(
this,
arrayOf(
Manifest.permission.ACCESS_FINE_LOCATION,
Manifest.permission.ACCESS_COARSE_LOCATION,
Manifest.permission.RECEIVE_SMS,
Manifest.permission.SEND_SMS,
Manifest.permission.READ_PHONE_STATE
),
101
)
return
}
if (!hasBackgroundLocation() && Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
ActivityCompat.requestPermissions(
this,
arrayOf(Manifest.permission.ACCESS_BACKGROUND_LOCATION),
102
)
return
}
if (!isBatteryUnrestricted() && Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
startActivity(Intent(Settings.ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS).apply {
data = Uri.parse("package:$packageName")
})
return
}
if (!isDeviceAdminEnabled()) {
val compName = ComponentName(this, SentinelDeviceAdminReceiver::class.java)
startActivity(Intent(DevicePolicyManager.ACTION_ADD_DEVICE_ADMIN).apply {
putExtra(DevicePolicyManager.EXTRA_DEVICE_ADMIN, compName)
putExtra(DevicePolicyManager.EXTRA_ADD_EXPLANATION, "Prevents thieves from uninstalling SentinelTrack without authorization.")
})
return
}
if (force) {
Toast.makeText(this, "All security permissions are already enabled!", Toast.LENGTH_SHORT).show()
}
}
}

