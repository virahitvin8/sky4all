package app.skyfall.mobile

import android.Manifest
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Bundle
import android.provider.Settings
import android.widget.ArrayAdapter
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.Spinner
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat

class MainActivity : AppCompatActivity() {

    private var client: GeminiLiveClient? = null
    private var active = false

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        val prefs = getSharedPreferences("skyfall", MODE_PRIVATE)
        val voices = listOf("Puck", "Charon", "Kore", "Fenrir", "Aoede", "Zephyr", "Leda", "Orus")

        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            val pad = (20 * resources.displayMetrics.density).toInt()
            setPadding(pad, pad, pad, pad)
        }

        val title = TextView(this).apply {
            text = "Skyfall Mobile"
            textSize = 24f
        }
        val statusView = TextView(this).apply {
            text = "Ready"
            setPadding(0, 12, 0, 20)
        }
        val keyInput = EditText(this).apply {
            hint = "Google Gemini API key"
            setText(prefs.getString("gemini_key", ""))
        }
        val voiceSpinner = Spinner(this).apply {
            adapter = ArrayAdapter(this@MainActivity, android.R.layout.simple_spinner_dropdown_item, voices)
            val saved = prefs.getString("voice", "Puck")
            val idx = voices.indexOf(saved)
            if (idx >= 0) setSelection(idx)
        }
        val accessBtn = Button(this).apply {
            text = "Enable Accessibility Control"
            setOnClickListener {
                startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS))
            }
        }
        val logView = TextView(this).apply {
            text = ""
            setPadding(0, 16, 0, 16)
        }
        val micBtn = Button(this).apply {
            text = "Start 2-Way Voice"
            setOnClickListener {
                if (active) {
                    client?.stop()
                    client = null
                    active = false
                    text = "Start 2-Way Voice"
                    statusView.text = "Stopped"
                    return@setOnClickListener
                }
                if (ContextCompat.checkSelfPermission(this@MainActivity, Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
                    ActivityCompat.requestPermissions(this@MainActivity, arrayOf(Manifest.permission.RECORD_AUDIO), 100)
                    return@setOnClickListener
                }
                val key = keyInput.text.toString().trim()
                if (key.isEmpty()) {
                    statusView.text = "Enter your Google Gemini API key first."
                    return@setOnClickListener
                }
                val voice = voiceSpinner.selectedItem.toString()
                prefs.edit().putString("gemini_key", key).putString("voice", voice).apply()
                active = true
                text = "Stop Voice"
                client = GeminiLiveClient(
                    apiKey = key,
                    voiceName = voice,
                    onStatus = { msg -> runOnUiThread { statusView.text = msg } },
                    onTranscript = { line -> runOnUiThread { logView.append("$line\n") } }
                ).also { it.start() }
            }
        }

        root.addView(title)
        root.addView(statusView)
        root.addView(keyInput)
        root.addView(voiceSpinner)
        root.addView(accessBtn)
        root.addView(micBtn)
        root.addView(ScrollView(this).apply { addView(logView) })
        setContentView(root)
    }

    override fun onDestroy() {
        client?.stop()
        super.onDestroy()
    }
}
