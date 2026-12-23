package com.shad.atyaf.telegram

import com.chaquo.python.Python
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

data class SendCodeResult(val status: String, val phoneCodeHash: String? = null, val error: String? = null)
data class SimpleResult(val status: String, val error: String? = null)

object TelegramBridge {

    private fun py() = Python.getInstance().getModule("telegram_client")

    @Suppress("UNCHECKED_CAST")
    private fun toMap(obj: Any?): Map<String, Any?> {
        return try {
            obj as? Map<String, Any?> ?: emptyMap()
        } catch (_: Exception) { emptyMap() }
    }

    suspend fun sendCode(phone: String, sessionPath: String, apiId: Int, apiHash: String): SendCodeResult =
        withContext(Dispatchers.IO) {
            try {
                val r = py().callAttr("send_code", phone, sessionPath, apiId, apiHash)
                    .toJava(Map::class.java) as Map<*, *>
                SendCodeResult(
                    status = (r["status"] as? String) ?: "error",
                    phoneCodeHash = r["phone_code_hash"] as? String,
                    error = r["error"] as? String
                )
            } catch (e: Exception) {
                SendCodeResult("error", error = e.message)
            }
        }

    suspend fun verifyCode(phone: String, code: String, phoneCodeHash: String, sessionPath: String, apiId: Int, apiHash: String): SimpleResult =
        withContext(Dispatchers.IO) {
            try {
                val r = py().callAttr("verify_code", phone, code, phoneCodeHash, sessionPath, apiId, apiHash)
                    .toJava(Map::class.java) as Map<*, *>
                SimpleResult(
                    status = (r["status"] as? String) ?: "error",
                    error = r["error"] as? String
                )
            } catch (e: Exception) {
                SimpleResult("error", e.message)
            }
        }

    suspend fun verify2FA(password: String, sessionPath: String, apiId: Int, apiHash: String): SimpleResult =
        withContext(Dispatchers.IO) {
            try {
                val r = py().callAttr("verify_2fa", password, sessionPath, apiId, apiHash)
                    .toJava(Map::class.java) as Map<*, *>
                SimpleResult(
                    status = (r["status"] as? String) ?: "error",
                    error = r["error"] as? String
                )
            } catch (e: Exception) {
                SimpleResult("error", e.message)
            }
        }

    suspend fun report(link: String, reason: String, message: String, sessionPath: String, apiId: Int, apiHash: String): SimpleResult =
        withContext(Dispatchers.IO) {
            try {
                val r = py().callAttr("report", link, reason, message, sessionPath, apiId, apiHash)
                    .toJava(Map::class.java) as Map<*, *>
                SimpleResult(
                    status = (r["status"] as? String) ?: "error",
                    error = r["error"] as? String
                )
            } catch (e: Exception) {
                SimpleResult("error", e.message)
            }
        }
}
