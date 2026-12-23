package `in`.voicepilot.mobile

import android.app.*
import android.content.*
import android.content.pm.ServiceInfo
import android.graphics.PixelFormat
import android.hardware.display.*
import android.media.ImageReader
import android.media.projection.*
import android.os.*
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

class ScreenLab : ComponentActivity() {
    private val consent = registerForActivityResult(ActivityResultContracts.StartActivityForResult()) { r ->
        if (r.resultCode == RESULT_OK && r.data != null) {
            startForegroundService(Intent(this, Monitor::class.java).putExtra("grant", r.data))
        } else if (!Monitor.live) Monitor.info = "Sharing declined"
    }
    override fun onCreate(state: Bundle?) {
        super.onCreate(state)
        setContent {
            MaterialTheme {
                Surface(modifier=Modifier.fillMaxSize()) {
                    Column(Modifier.padding(28.dp).systemBarsPadding(),verticalArrangement=Arrangement.spacedBy(18.dp)) {
                        Text("VaaniOrbit",style=MaterialTheme.typography.labelLarge)
                        Text("Screen activity",style=MaterialTheme.typography.headlineLarge)
                        Text("Share a test window. For up to 60 seconds, the app measures changes in brightness. It keeps only a small sample in memory. No frames are saved or uploaded. Protected content may appear blank.")
                        Text(Monitor.info)
                        Button(enabled=!Monitor.live,onClick={
                            consent.launch(getSystemService(MediaProjectionManager::class.java).createScreenCaptureIntent())
                        }) { Text("Choose what to share") }
                        OutlinedButton(enabled=Monitor.live,onClick={stopService(Intent(this@ScreenLab,Monitor::class.java))}) {Text("Stop sharing")}
                        Text("Use the notification or system screen-share control to stop from another app. This feature does not interpret screen content.")
                    }
                }
            }
        }
    }
}

class Monitor : Service() {
    companion object {
        var live by mutableStateOf(false)
        var info by mutableStateOf("Sharing off")
    }
    private var projection: MediaProjection?=null
    private var display: VirtualDisplay?=null
    private var reader: ImageReader?=null
    private val handler=Handler(Looper.getMainLooper())
    private var previous: IntArray?=null
    private var last=0L
    private var count=0
    override fun onBind(intent: Intent?): IBinder?=null
    @Suppress("DEPRECATION")
    override fun onStartCommand(intent: Intent?,flags: Int,id: Int): Int {
        if(intent?.action=="STOP"){stopSelf();return START_NOT_STICKY}
        if(live)return START_NOT_STICKY
        val grant=intent?.getParcelableExtra<Intent>("grant")
        if(grant==null){stopSelf();return START_NOT_STICKY}
        try {
            getSystemService(NotificationManager::class.java).createNotificationChannel(
                NotificationChannel("display","Screen activity",NotificationManager.IMPORTANCE_LOW))
            val stop=PendingIntent.getService(this,1,Intent(this,Monitor::class.java).setAction("STOP"),PendingIntent.FLAG_IMMUTABLE)
            val note=Notification.Builder(this,"display").setSmallIcon(android.R.drawable.ic_menu_view)
                .setContentTitle("VaaniOrbit • measuring screen changes").setContentText("Tap to stop sharing")
                .setContentIntent(stop).setOngoing(true).build()
            startForeground(7,note,ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION)
            val p=getSystemService(MediaProjectionManager::class.java).getMediaProjection(Activity.RESULT_OK,grant) ?: error("No grant")
            projection=p
            p.registerCallback(object:MediaProjection.Callback(){override fun onStop(){stopSelf()}},handler)
            val metrics=resources.displayMetrics
            val w=240
            val h=(w*metrics.heightPixels/metrics.widthPixels).coerceIn(100,700)
            val sink=ImageReader.newInstance(w,h,PixelFormat.RGBA_8888,2)
            reader=sink
            sink.setOnImageAvailableListener({source->
                if(live)source.acquireLatestImage()?.use { frame->
                    val now=SystemClock.elapsedRealtime()
                    if(now-last>=800){
                        if(getSystemService(KeyguardManager::class.java).isDeviceLocked){stopSelf();return@use}
                        val plane=frame.planes[0]
                        val buf=plane.buffer
                        val sample=IntArray(256){i->
                            val offset=((i/16)*h/16)*plane.rowStride+((i%16)*w/16)*plane.pixelStride
                            ((buf.get(offset).toInt() and 255)+(buf.get(offset+1).toInt() and 255)+(buf.get(offset+2).toInt() and 255))/3
                        }
                        val before=previous
                        val changed=if(before==null)0 else sample.indices.count{k->kotlin.math.abs(sample[k]-before[k])>20}
                        previous=sample
                        count++
                        last=now
                        info="Sample $count · ${changed*100/256}% of points changed"
                    }
                }
            },handler)
            display=p.createVirtualDisplay("VaaniOrbit",w,h,metrics.densityDpi,DisplayManager.VIRTUAL_DISPLAY_FLAG_AUTO_MIRROR,sink.surface,null,handler)
            live=true
            info="Sharing · waiting for first frame"
            handler.postDelayed({stopSelf()},60000)
        } catch(e:Exception){info="Screen session unavailable";stopSelf()}
        return START_NOT_STICKY
    }
    override fun onDestroy(){
        live=false
        handler.removeCallbacksAndMessages(null)
        reader?.setOnImageAvailableListener(null,null)
        display?.release()
        reader?.close()
        projection?.stop()
        previous=null
        info="Stopped · $count samples processed"
        super.onDestroy()
    }
}
