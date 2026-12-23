package com.shad.atyaf

import android.app.Application
import com.chaquo.python.Python
import com.chaquo.python.android.AndroidPlatform
import com.shad.atyaf.data.AccountStore
import com.shad.atyaf.data.LogStore
import com.shad.atyaf.data.SettingsStore

class AtyafApp : Application() {
    override fun onCreate() {
        super.onCreate()
        if (!Python.isStarted()) {
            Python.start(AndroidPlatform(this))
        }
        SettingsStore.init(this)
        AccountStore.init(this)
        LogStore.init(this)
    }
}
