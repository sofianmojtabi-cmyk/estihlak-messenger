/*
 * This is the source code of Telegram for Android v. 1.3.x.
 * It is licensed under GNU GPL v. 2 or later.
 * You should have received a copy of the license in this archive (see LICENSE).
 *
 * Copyright Nikolai Kudashov, 2013-2018.
 *
 * Modified for the ECHANGETEC build: the service now runs as a foreground
 * service so Android does not kill the connection while the app is closed.
 */

package org.telegram.messenger;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.Service;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.Build;
import android.os.IBinder;

public class NotificationsService extends Service {

    private static final String KEEPALIVE_CHANNEL_ID = "echangetec_keepalive";
    private static final int KEEPALIVE_NOTIFICATION_ID = 98765;

    @Override
    public void onCreate() {
        super.onCreate();
        ApplicationLoader.postInitApplication();
        startForegroundSafely();
    }

    private void startForegroundSafely() {
        try {
            if (Build.VERSION.SDK_INT >= 26) {
                NotificationManager manager = (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
                if (manager != null && manager.getNotificationChannel(KEEPALIVE_CHANNEL_ID) == null) {
                    NotificationChannel channel = new NotificationChannel(KEEPALIVE_CHANNEL_ID, getString(R.string.AppName), NotificationManager.IMPORTANCE_MIN);
                    channel.setShowBadge(false);
                    channel.setSound(null, null);
                    manager.createNotificationChannel(channel);
                }
            }
            Notification.Builder builder;
            if (Build.VERSION.SDK_INT >= 26) {
                builder = new Notification.Builder(this, KEEPALIVE_CHANNEL_ID);
            } else {
                builder = new Notification.Builder(this);
            }
            builder.setSmallIcon(getApplicationInfo().icon)
                    .setContentTitle(getString(R.string.AppName))
                    .setOngoing(true)
                    .setShowWhen(false)
                    .setPriority(Notification.PRIORITY_MIN);
            Notification notification = builder.build();
            if (Build.VERSION.SDK_INT >= 29) {
                startForeground(KEEPALIVE_NOTIFICATION_ID, notification, android.content.pm.ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC);
            } else {
                startForeground(KEEPALIVE_NOTIFICATION_ID, notification);
            }
        } catch (Throwable ignore) {

        }
    }

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        startForegroundSafely();
        return START_STICKY;
    }

    @Override
    public IBinder onBind(Intent intent) {
        return null;
    }

    public void onDestroy() {
        super.onDestroy();
        SharedPreferences preferences = MessagesController.getGlobalNotificationsSettings();
        if (preferences.getBoolean("pushService", true)) {
            Intent intent = new Intent("org.telegram.start");
            intent.setPackage(getPackageName());
            sendBroadcast(intent);
        }
    }
}
