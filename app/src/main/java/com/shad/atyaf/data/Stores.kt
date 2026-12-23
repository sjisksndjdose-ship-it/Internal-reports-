package com.shad.atyaf.data

import android.content.Context
import android.content.SharedPreferences
import org.json.JSONArray
import org.json.JSONObject
import java.io.File

data class Account(val phone: String, val sessionPath: String, val name: String = "")
data class ReportLog(
    val id: String,
    val timestamp: Long,
    val link: String,
    val violationLabel: String,
    val reason: String,
    val template: String,
    val status: String,
    val error: String = ""
)

object SettingsStore {
    private lateinit var prefs: SharedPreferences
    fun init(ctx: Context) { prefs = ctx.getSharedPreferences("atyaf_settings", Context.MODE_PRIVATE) }

    var apiId: Int
        get() = prefs.getInt("api_id", 0)
        set(v) { prefs.edit().putInt("api_id", v).apply() }

    var apiHash: String
        get() = prefs.getString("api_hash", "") ?: ""
        set(v) { prefs.edit().putString("api_hash", v).apply() }

    var seenWelcome: Boolean
        get() = prefs.getBoolean("seen_welcome", false)
        set(v) { prefs.edit().putBoolean("seen_welcome", v).apply() }
}

object AccountStore {
    private lateinit var prefs: SharedPreferences
    private lateinit var filesDir: File

    fun init(ctx: Context) {
        prefs = ctx.getSharedPreferences("atyaf_accounts", Context.MODE_PRIVATE)
        filesDir = ctx.filesDir
    }

    fun list(): List<Account> {
        val raw = prefs.getString("accounts", "[]") ?: "[]"
        val arr = JSONArray(raw)
        return (0 until arr.length()).map { i ->
            val o = arr.getJSONObject(i)
            Account(
                phone = o.getString("phone"),
                sessionPath = o.getString("sessionPath"),
                name = o.optString("name", "")
            )
        }
    }

    fun save(accounts: List<Account>) {
        val arr = JSONArray()
        accounts.forEach {
            arr.put(JSONObject().apply {
                put("phone", it.phone)
                put("sessionPath", it.sessionPath)
                put("name", it.name)
            })
        }
        prefs.edit().putString("accounts", arr.toString()).apply()
    }

    fun add(account: Account) {
        val current = list().filter { it.phone != account.phone }
        save(current + account)
    }

    fun remove(phone: String) {
        val current = list().filter { it.phone != phone }
        save(current)
        // حذف ملف الجلسة
        try {
            File(filesDir, "sessions/$phone.session").delete()
            File(filesDir, "sessions/$phone.session-journal").delete()
        } catch (_: Exception) {}
    }

    fun sessionPath(ctx: Context, phone: String): String {
        val dir = File(ctx.filesDir, "sessions").apply { mkdirs() }
        return File(dir, "$phone.session").absolutePath
    }
}

object LogStore {
    private lateinit var prefs: SharedPreferences

    fun init(ctx: Context) {
        prefs = ctx.getSharedPreferences("atyaf_logs", Context.MODE_PRIVATE)
    }

    fun list(): List<ReportLog> {
        val raw = prefs.getString("logs", "[]") ?: "[]"
        val arr = JSONArray(raw)
        return (0 until arr.length()).map { i ->
            val o = arr.getJSONObject(i)
            ReportLog(
                id = o.getString("id"),
                timestamp = o.getLong("timestamp"),
                link = o.getString("link"),
                violationLabel = o.getString("violationLabel"),
                reason = o.optString("reason", ""),
                template = o.optString("template", ""),
                status = o.getString("status"),
                error = o.optString("error", "")
            )
        }.sortedByDescending { it.timestamp }
    }

    fun add(log: ReportLog) {
        val current = list().take(500) // حد أقصى 500
        val all = listOf(log) + current
        val arr = JSONArray()
        all.forEach {
            arr.put(JSONObject().apply {
                put("id", it.id)
                put("timestamp", it.timestamp)
                put("link", it.link)
                put("violationLabel", it.violationLabel)
                put("reason", it.reason)
                put("template", it.template)
                put("status", it.status)
                put("error", it.error)
            })
        }
        prefs.edit().putString("logs", arr.toString()).apply()
    }

    fun clear() { prefs.edit().putString("logs", "[]").apply() }
}
