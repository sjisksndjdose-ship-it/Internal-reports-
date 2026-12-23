package com.shad.atyaf.ui

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import com.shad.atyaf.data.Account
import com.shad.atyaf.data.AccountStore
import com.shad.atyaf.data.SettingsStore
import com.shad.atyaf.telegram.TelegramBridge
import kotlinx.coroutines.launch

private enum class Step { Phone, Code, TwoFA }

@Composable
fun AddAccountFlow(onDismiss: () -> Unit, onDone: () -> Unit) {
    val ctx = LocalContext.current
    val scope = rememberCoroutineScope()

    var step by remember { mutableStateOf(Step.Phone) }
    var phone by remember { mutableStateOf("+964") }
    var code by remember { mutableStateOf("") }
    var phoneCodeHash by remember { mutableStateOf("") }
    var password by remember { mutableStateOf("") }
    var sessionPath by remember { mutableStateOf("") }
    var error by remember { mutableStateOf("") }
    var loading by remember { mutableStateOf(false) }

    AlertDialog(
        onDismissRequest = { if (!loading) onDismiss() },
        title = {
            Text(when (step) {
                Step.Phone -> "إضافة حساب"
                Step.Code -> "رمز التحقق"
                Step.TwoFA -> "التحقق الثنائي"
            })
        },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                when (step) {
                    Step.Phone -> {
                        Text("أدخل رقم الهاتف مع رمز الدولة")
                        OutlinedTextField(
                            value = phone,
                            onValueChange = { phone = it },
                            label = { Text("رقم الهاتف") },
                            placeholder = { Text("+964xxxxxxxxx") },
                            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Phone),
                            modifier = Modifier.fillMaxWidth()
                        )
                        if (SettingsStore.apiId == 0 || SettingsStore.apiHash.isBlank()) {
                            Text(
                                "⚠ إعدادات API غير مضبوطة. اضبطها من الإعدادات أولاً.",
                                color = MaterialTheme.colorScheme.error,
                                style = MaterialTheme.typography.bodySmall
                            )
                        }
                    }
                    Step.Code -> {
                        Text("أدخل رمز التحقق المرسل لتطبيق تيليجرام")
                        OutlinedTextField(
                            value = code,
                            onValueChange = { code = it.filter { c -> c.isDigit() }.take(6) },
                            label = { Text("الرمز") },
                            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                            modifier = Modifier.fillMaxWidth()
                        )
                    }
                    Step.TwoFA -> {
                        Text("هذا الحساب محمي بكلمة مرور")
                        OutlinedTextField(
                            value = password,
                            onValueChange = { password = it },
                            label = { Text("كلمة المرور") },
                            visualTransformation = PasswordVisualTransformation(),
                            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password),
                            modifier = Modifier.fillMaxWidth()
                        )
                    }
                }

                if (error.isNotBlank()) {
                    Text(error, color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodySmall)
                }
                if (loading) {
                    LinearProgressIndicator(modifier = Modifier.fillMaxWidth())
                }
            }
        },
        confirmButton = {
            TextButton(
                enabled = !loading,
                onClick = {
                    error = ""
                    when (step) {
                        Step.Phone -> {
                            if (phone.length < 10) { error = "رقم غير صالح"; return@TextButton }
                            if (SettingsStore.apiId == 0 || SettingsStore.apiHash.isBlank()) {
                                error = "اضبط API أولاً"; return@TextButton
                            }
                            loading = true
                            scope.launch {
                                sessionPath = AccountStore.sessionPath(ctx, phone)
                                val res = TelegramBridge.sendCode(
                                    phone, sessionPath, SettingsStore.apiId, SettingsStore.apiHash
                                )
                                loading = false
                                if (res.status == "ok" && res.phoneCodeHash != null) {
                                    phoneCodeHash = res.phoneCodeHash
                                    step = Step.Code
                                } else {
                                    error = res.error ?: "فشل إرسال الرمز"
                                }
                            }
                        }
                        Step.Code -> {
                            if (code.length < 5) { error = "رمز قصير"; return@TextButton }
                            loading = true
                            scope.launch {
                                val res = TelegramBridge.verifyCode(
                                    phone, code, phoneCodeHash, sessionPath,
                                    SettingsStore.apiId, SettingsStore.apiHash
                                )
                                loading = false
                                when (res.status) {
                                    "ok" -> {
                                        AccountStore.add(Account(phone, sessionPath))
                                        onDone()
                                    }
                                    "need_2fa" -> step = Step.TwoFA
                                    else -> error = res.error ?: "رمز خاطئ"
                                }
                            }
                        }
                        Step.TwoFA -> {
                            if (password.isBlank()) { error = "أدخل كلمة المرور"; return@TextButton }
                            loading = true
                            scope.launch {
                                val res = TelegramBridge.verify2FA(
                                    password, sessionPath,
                                    SettingsStore.apiId, SettingsStore.apiHash
                                )
                                loading = false
                                if (res.status == "ok") {
                                    AccountStore.add(Account(phone, sessionPath))
                                    onDone()
                                } else {
                                    error = res.error ?: "كلمة مرور خاطئة"
                                }
                            }
                        }
                    }
                }
            ) { Text("متابعة") }
        },
        dismissButton = {
            TextButton(enabled = !loading, onClick = onDismiss) { Text("إلغاء") }
        }
    )
}
