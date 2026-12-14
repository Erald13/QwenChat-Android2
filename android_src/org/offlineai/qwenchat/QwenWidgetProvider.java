package org.offlineai.qwenchat;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.Context;
import android.content.Intent;
import android.widget.RemoteViews;

import org.kivy.android.PythonActivity;

/** Home screen widget: every tap opens the app with an action that widget_actions.py reads. */
public class QwenWidgetProvider extends AppWidgetProvider {
    private static final String PREFIX = "org.offlineai.qwenchat.widget.";

    @Override
    public void onUpdate(Context context, AppWidgetManager manager, int[] ids) {
        RemoteViews views = new RemoteViews(context.getPackageName(), R.layout.qwen_widget);
        int[] buttons = {R.id.widget_open, R.id.widget_new, R.id.widget_explain,
                         R.id.widget_translate, R.id.widget_write};
        String[] actions = {"OPEN", "NEW_CHAT", "EXPLAIN", "TRANSLATE", "WRITE"};
        for (int i = 0; i < buttons.length; i++) {
            Intent intent = new Intent(context, PythonActivity.class);
            intent.setAction(PREFIX + actions[i]);  // distinct actions = distinct PendingIntents
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            views.setOnClickPendingIntent(buttons[i], PendingIntent.getActivity(
                    context, i, intent,
                    PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE));
        }
        manager.updateAppWidget(ids, views);
    }
}
