package app.skyfall.mobile

import android.annotation.SuppressLint
import android.media.AudioAttributes
import android.media.AudioFormat
import android.media.AudioRecord
import android.media.AudioTrack
import android.media.MediaRecorder
import android.util.Base64
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.Response
import okhttp3.WebSocket
import okhttp3.WebSocketListener
import org.json.JSONArray
import org.json.JSONObject
import java.util.concurrent.TimeUnit
import kotlin.concurrent.thread

class GeminiLiveClient(
    private val apiKey: String,
    private val voiceName: String,
    private val onStatus: (String) -> Unit,
    private val onTranscript: (String) -> Unit
) {
    private val client = OkHttpClient.Builder()
        .readTimeout(0, TimeUnit.MILLISECONDS)
        .build()

    private var webSocket: WebSocket? = null
    @Volatile private var running = false
    private var recorder: AudioRecord? = null
    private var player: AudioTrack? = null

    @SuppressLint("MissingPermission")
    fun start() {
        if (running) return
        running = true
        onStatus("Connecting to Gemini Live…")

        val url = "wss://generativelanguage.googleapis.com/ws/google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContent?key=$apiKey"
        val request = Request.Builder().url(url).build()

        val outBufSize = AudioTrack.getMinBufferSize(
            24000,
            AudioFormat.CHANNEL_OUT_MONO,
            AudioFormat.ENCODING_PCM_16BIT
        )
        player = AudioTrack.Builder()
            .setAudioAttributes(
                AudioAttributes.Builder()
                    .setUsage(AudioAttributes.USAGE_ASSISTANT)
                    .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
                    .build()
            )
            .setAudioFormat(
                AudioFormat.Builder()
                    .setEncoding(AudioFormat.ENCODING_PCM_16BIT)
                    .setSampleRate(24000)
                    .setChannelMask(AudioFormat.CHANNEL_OUT_MONO)
                    .build()
            )
            .setBufferSizeInBytes(outBufSize.coerceAtLeast(4096))
            .setTransferMode(AudioTrack.MODE_STREAM)
            .build()
        player?.play()

        webSocket = client.newWebSocket(request, object : WebSocketListener() {
            override fun onOpen(ws: WebSocket, response: Response) {
                val setup = JSONObject().put(
                    "setup",
                    JSONObject()
                        .put("model", "models/gemini-2.0-flash-exp")
                        .put(
                            "generationConfig",
                            JSONObject()
                                .put("responseModalities", JSONArray().put("AUDIO"))
                                .put(
                                    "speechConfig",
                                    JSONObject().put(
                                        "voiceConfig",
                                        JSONObject().put(
                                            "prebuiltVoiceConfig",
                                            JSONObject().put("voiceName", voiceName)
                                        )
                                    )
                                )
                        )
                        .put(
                            "systemInstruction",
                            JSONObject().put(
                                "parts",
                                JSONArray().put(
                                    JSONObject().put(
                                        "text",
                                        "You are Skyfall on Android. Help the user control their phone and answer concisely by voice."
                                    )
                                )
                            )
                        )
                        .put("inputAudioTranscription", JSONObject())
                        .put("outputAudioTranscription", JSONObject())
                        .put("tools", buildTools())
                )
                ws.send(setup.toString())
            }

            override fun onMessage(ws: WebSocket, text: String) {
                handleServerMessage(ws, text)
            }

            override fun onFailure(ws: WebSocket, t: Throwable, response: Response?) {
                onStatus("Connection error: ${t.message}")
                stop()
            }

            override fun onClosed(ws: WebSocket, code: Int, reason: String) {
                onStatus("Disconnected")
                stop()
            }
        })
    }

    @SuppressLint("MissingPermission")
    private fun startMicLoop() {
        val sampleRate = 16000
        val minBuf = AudioRecord.getMinBufferSize(
            sampleRate,
            AudioFormat.CHANNEL_IN_MONO,
            AudioFormat.ENCODING_PCM_16BIT
        ).coerceAtLeast(3200)

        recorder = AudioRecord(
            MediaRecorder.AudioSource.VOICE_COMMUNICATION,
            sampleRate,
            AudioFormat.CHANNEL_IN_MONO,
            AudioFormat.ENCODING_PCM_16BIT,
            minBuf
        )
        recorder?.startRecording()
        onStatus("Listening continuously (2-way voice)…")

        thread(isDaemon = true) {
            val buf = ByteArray(1600)
            while (running) {
                val read = recorder?.read(buf, 0, buf.size) ?: -1
                if (read > 0) {
                    val b64 = Base64.encodeToString(buf, 0, read, Base64.NO_WRAP)
                    val msg = JSONObject().put(
                        "realtimeInput",
                        JSONObject().put(
                            "audio",
                            JSONObject()
                                .put("mimeType", "audio/pcm;rate=16000")
                                .put("data", b64)
                        )
                    )
                    webSocket?.send(msg.toString())
                }
            }
        }
    }

    private fun handleServerMessage(ws: WebSocket, raw: String) {
        val json = JSONObject(raw)
        if (json.has("setupComplete")) {
            startMicLoop()
            return
        }
        val content = json.optJSONObject("serverContent")
        if (content != null) {
            val modelTurn = content.optJSONObject("modelTurn")
            val parts = modelTurn?.optJSONArray("parts")
            if (parts != null) {
                for (i in 0 until parts.length()) {
                    val inline = parts.optJSONObject(i)?.optJSONObject("inlineData")
                    if (inline != null && inline.optString("mimeType").startsWith("audio/pcm")) {
                        val pcm = Base64.decode(inline.optString("data"), Base64.DEFAULT)
                        player?.write(pcm, 0, pcm.size)
                    }
                }
            }
            content.optJSONObject("outputTranscription")?.optString("text")?.let {
                if (it.isNotBlank()) onTranscript("Skyfall: $it")
            }
            content.optJSONObject("inputTranscription")?.optString("text")?.let {
                if (it.isNotBlank()) onTranscript("You: $it")
            }
        }

        val toolCall = json.optJSONObject("toolCall")
        val calls = toolCall?.optJSONArray("functionCalls")
        if (calls != null) {
            val responses = JSONArray()
            for (i in 0 until calls.length()) {
                val call = calls.getJSONObject(i)
                val result = executeTool(call.getString("name"), call.optJSONObject("args"))
                responses.put(
                    JSONObject()
                        .put("id", call.getString("id"))
                        .put("name", call.getString("name"))
                        .put("response", JSONObject().put("result", result))
                )
            }
            ws.send(JSONObject().put("toolResponse", JSONObject().put("functionResponses", responses)).toString())
        }
    }

    private fun executeTool(name: String, args: JSONObject?): String {
        val svc = SkyfallAccessibilityService.instance
            ?: return "Accessibility service is not enabled."
        val ok = when (name) {
            "tap" -> svc.tap(args?.optDouble("x", 0.0)?.toFloat() ?: 0f, args?.optDouble("y", 0.0)?.toFloat() ?: 0f)
            "scroll" -> svc.scroll(args?.optString("direction", "down") ?: "down")
            "back" -> svc.pressBack()
            "home" -> svc.pressHome()
            "recents" -> svc.openRecents()
            else -> false
        }
        return if (ok) "ok" else "failed"
    }

    private fun buildTools(): JSONArray {
        fun fn(name: String, desc: String, props: JSONObject = JSONObject()) =
            JSONObject()
                .put("name", name)
                .put("description", desc)
                .put(
                    "parameters",
                    JSONObject()
                        .put("type", "OBJECT")
                        .put("properties", props)
                )

        val decls = JSONArray()
            .put(
                fn(
                    "tap",
                    "Tap screen coordinates",
                    JSONObject()
                        .put("x", JSONObject().put("type", "NUMBER"))
                        .put("y", JSONObject().put("type", "NUMBER"))
                )
            )
            .put(
                fn(
                    "scroll",
                    "Scroll up or down",
                    JSONObject().put("direction", JSONObject().put("type", "STRING"))
                )
            )
            .put(fn("back", "Press Android Back"))
            .put(fn("home", "Press Android Home"))
            .put(fn("recents", "Open recent apps"))

        return JSONArray().put(JSONObject().put("functionDeclarations", decls))
    }

    fun stop() {
        running = false
        try { recorder?.stop() } catch (_: Exception) {}
        try { recorder?.release() } catch (_: Exception) {}
        recorder = null
        try { player?.stop() } catch (_: Exception) {}
        try { player?.release() } catch (_: Exception) {}
        player = null
        webSocket?.close(1000, "Stopped")
        webSocket = null
    }
}
