package com.wb.qingyu;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.DialogInterface;
import android.content.SharedPreferences;
import android.content.res.ColorStateList;
import android.content.res.Configuration;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.text.TextUtils;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStreamReader;
import java.io.OutputStreamWriter;
import java.util.ArrayList;
import java.util.List;

public class MainActivity extends Activity {

    // ================= MD3 色板 =================
    static class Pal {
        int primary, onPrimary, primaryContainer, onPrimaryContainer;
        int secondaryContainer, onSecondaryContainer;
        int error, onError, errorContainer, onErrorContainer;
        int surface, onSurface, surfaceVariant, onSurfaceVariant;
        int outline, outlineVariant;
        int surfaceContainerLow, surfaceContainer, surfaceContainerHigh, surfaceContainerHighest;
        int inverseSurface, inverseOnSurface;

        static int blend(int c1, int c2, float f) {
            int r = (int) (Color.red(c1) * (1 - f) + Color.red(c2) * f);
            int g = (int) (Color.green(c1) * (1 - f) + Color.green(c2) * f);
            int b = (int) (Color.blue(c1) * (1 - f) + Color.blue(c2) * f);
            return Color.rgb(r, g, b);
        }

        static Pal load(Activity a, boolean dynamic, boolean night) {
            Pal p = new Pal();
            boolean ok = false;
            if (dynamic) {
                try {
                    int a1 = sys(a, night ? "system_accent1_80" : "system_accent1_40");
                    if (a1 != 0) {
                        ok = true;
                        int a1c = sys(a, night ? "system_accent1_30" : "system_accent1_90");
                        p.primary = a1;
                        p.onPrimary = sys(a, night ? "system_accent1_20" : "system_accent1_100");
                        p.primaryContainer = a1c;
                        p.onPrimaryContainer = sys(a, night ? "system_accent1_90" : "system_accent1_10");
                        p.secondaryContainer = sys(a, night ? "system_accent2_30" : "system_accent2_90");
                        p.onSecondaryContainer = sys(a, night ? "system_accent2_90" : "system_accent2_10");
                        p.error = sys(a, night ? "system_error_80" : "system_error_40");
                        p.onError = sys(a, night ? "system_error_20" : "system_error_100");
                        p.errorContainer = sys(a, night ? "system_error_30" : "system_error_90");
                        p.onErrorContainer = sys(a, night ? "system_error_90" : "system_error_10");
                        p.surface = sys(a, night ? "system_neutral1_10" : "system_neutral1_98");
                        p.onSurface = sys(a, night ? "system_neutral1_90" : "system_neutral1_10");
                        p.surfaceVariant = sys(a, night ? "system_neutral2_30" : "system_neutral2_90");
                        p.onSurfaceVariant = sys(a, night ? "system_neutral2_80" : "system_neutral2_30");
                        p.outline = sys(a, night ? "system_neutral2_60" : "system_neutral2_50");
                        p.outlineVariant = sys(a, night ? "system_neutral2_30" : "system_neutral2_80");
                        p.inverseSurface = sys(a, night ? "system_neutral1_90" : "system_neutral1_20");
                        p.inverseOnSurface = sys(a, night ? "system_neutral1_10" : "system_neutral1_95");
                    }
                } catch (Throwable ignore) {
                }
            }
            if (!ok) {
                if (night) {
                    p.primary = 0xFF4FD8BE;
                    p.onPrimary = 0xFF00382E;
                    p.primaryContainer = 0xFF005142;
                    p.onPrimaryContainer = 0xFF72F7DC;
                    p.secondaryContainer = 0xFF1E4D43;
                    p.onSecondaryContainer = 0xFFB7F2E2;
                    p.error = 0xFFFFB4AB;
                    p.onError = 0xFF690005;
                    p.errorContainer = 0xFF93000A;
                    p.onErrorContainer = 0xFFFFDAD6;
                    p.surface = 0xFF0F1513;
                    p.onSurface = 0xFFDDE4E0;
                    p.surfaceVariant = 0xFF3F4945;
                    p.onSurfaceVariant = 0xFFBEC9C4;
                    p.outline = 0xFF889390;
                    p.outlineVariant = 0xFF3F4945;
                    p.inverseSurface = 0xFFDDE4E0;
                    p.inverseOnSurface = 0xFF0F1513;
                } else {
                    p.primary = 0xFF006B5A;
                    p.onPrimary = 0xFFFFFFFF;
                    p.primaryContainer = 0xFF9EF2DD;
                    p.onPrimaryContainer = 0xFF00201A;
                    p.secondaryContainer = 0xFFCDE8DF;
                    p.onSecondaryContainer = 0xFF0A3A31;
                    p.error = 0xFFBA1A1A;
                    p.onError = 0xFFFFFFFF;
                    p.errorContainer = 0xFFFFDAD6;
                    p.onErrorContainer = 0xFF410002;
                    p.surface = 0xFFF5FBF7;
                    p.onSurface = 0xFF171D1B;
                    p.surfaceVariant = 0xFFDAE5E0;
                    p.onSurfaceVariant = 0xFF3F4945;
                    p.outline = 0xFF6F7975;
                    p.outlineVariant = 0xFFBEC9C4;
                    p.inverseSurface = 0xFF2C3230;
                    p.inverseOnSurface = 0xFFEDF2EF;
                }
            }
            if (night) {
                p.surfaceContainerLow = blend(p.surface, p.onSurface, 0.05f);
                p.surfaceContainer = blend(p.surface, p.onSurface, 0.08f);
                p.surfaceContainerHigh = blend(p.surface, p.onSurface, 0.12f);
                p.surfaceContainerHighest = blend(p.surface, p.onSurface, 0.16f);
            } else {
                p.surfaceContainerLow = blend(p.surface, p.onSurface, 0.02f);
                p.surfaceContainer = blend(p.surface, p.onSurface, 0.04f);
                p.surfaceContainerHigh = blend(p.surface, p.onSurface, 0.07f);
                p.surfaceContainerHighest = blend(p.surface, p.onSurface, 0.10f);
            }
            return p;
        }

        static int sys(Activity a, String name) {
            int id = a.getResources().getIdentifier(name, "color", "android");
            if (id == 0) return 0;
            try {
                return a.getColor(id);
            } catch (Throwable t) {
                return 0;
            }
        }
    }

    // ================= 状态 =================
    static final String[] CAT = {"", "外部应用缓存", "应用内部缓存", "应用日志", "商店安装包缓存", "系统日志", "回收站"};
    static final String[] CAT_DESC = {
            "",
            "Android/data 下各 App 的 cache 目录，不含游戏",
            "App 私有 cache / code_cache，跳过系统核心应用",
            "App 的 xlog / logs / crash 等诊断日志目录",
            "软件商店下载的 APK 安装包与视频缓存",
            "系统持久化日志与电池统计备份",
            "文件管理器与录音机的回收站目录"
    };

    static class Item {
        int cat;
        boolean dir;
        long kb;
        String path;
        CheckBox box;
    }

    Pal p;
    boolean night, busy, rootOk, onboarded;
    SharedPreferences prefs;
    File workDir;
    final Handler ui = new Handler(Looper.getMainLooper());
    final List<Item> items = new ArrayList<Item>();

    LinearLayout listBox;
    TextView sumBig, sumSub, snackView, emptyHint;
    Button cleanBtn, ramBtn, topScanBtn;
    ProgressBar prog;

    // ================= 生命周期 =================
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        workDir = getFilesDir();
        prefs = getSharedPreferences("qingyu", MODE_PRIVATE);
        night = (getResources().getConfiguration().uiMode & Configuration.UI_MODE_NIGHT_MASK)
                == Configuration.UI_MODE_NIGHT_YES;
        p = Pal.load(this, true, night);
        onboarded = prefs.getBoolean("onboarded", false);
        if (onboarded) showMain(true);
        else showOnboarding();
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (onboarded && !rootOk && !busy && listBox != null) checkRootAndScan(false);
    }

    private void applySystemBars() {
        Window w = getWindow();
        w.setStatusBarColor(p.surface);
        w.setNavigationBarColor(p.surface);
        View decor = w.getDecorView();
        int flags = decor.getSystemUiVisibility();
        if (!night) flags |= View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR | View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR;
        else flags &= ~(View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR | View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR);
        decor.setSystemUiVisibility(flags);
    }

    // ================= 通用 UI 构造 =================
    private int dp(int v) {
        return (int) TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v, getResources().getDisplayMetrics());
    }

    private TextView tv(String text, float sp, int color, boolean medium) {
        TextView t = new TextView(this);
        t.setText(text);
        t.setTextSize(TypedValue.COMPLEX_UNIT_SP, sp);
        t.setTextColor(color);
        if (medium) t.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL));
        t.setLineSpacing(0, 1.15f);
        return t;
    }

    private GradientDrawable round(int color, int radiusDp) {
        GradientDrawable g = new GradientDrawable();
        g.setColor(color);
        g.setCornerRadius(dp(radiusDp));
        return g;
    }

    private Button m3Button(String text, int bg, int fg, boolean stroke, int strokeColor, int iconRes) {
        Button b = new Button(this);
        b.setText(text);
        b.setAllCaps(false);
        b.setTextSize(TypedValue.COMPLEX_UNIT_SP, 14);
        b.setTextColor(fg);
        b.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL));
        b.setMinHeight(0);
        b.setMinWidth(0);
        b.setPadding(dp(18), 0, dp(18), 0);
        b.setStateListAnimator(null);
        GradientDrawable g = new GradientDrawable();
        g.setCornerRadius(dp(26));
        g.setColor(bg);
        if (stroke) g.setStroke(dp(1), strokeColor);
        b.setBackground(g);
        if (iconRes != 0) {
            b.setCompoundDrawablesWithIntrinsicBounds(iconRes, 0, 0, 0);
            b.setCompoundDrawablePadding(dp(8));
            android.graphics.drawable.Drawable d = b.getCompoundDrawables()[0];
            if (d != null) d.setTint(fg);
            b.setGravity(Gravity.CENTER);
        }
        return b;
    }

    private ImageView iconView(int res, int tint, int sizeDp) {
        ImageView iv = new ImageView(this);
        iv.setImageResource(res);
        iv.setColorFilter(tint);
        iv.setLayoutParams(new LinearLayout.LayoutParams(dp(sizeDp), dp(sizeDp)));
        return iv;
    }

    private ColorStateList tint(int checked, int unchecked) {
        return new ColorStateList(
                new int[][]{{android.R.attr.state_checked}, {-android.R.attr.state_checked}},
                new int[]{checked, unchecked});
    }

    private void showSnack(String msg) {
        if (snackView == null) {
            Toast.makeText(this, msg, Toast.LENGTH_SHORT).show();
            return;
        }
        snackView.setText(msg);
        snackView.setVisibility(View.VISIBLE);
        ui.removeCallbacks(hideSnack);
        ui.postDelayed(hideSnack, 3600);
    }

    final Runnable hideSnack = new Runnable() {
        public void run() {
            if (snackView != null) snackView.setVisibility(View.GONE);
        }
    };

    // ================= 首次授权引导 =================
    private void showOnboarding() {
        applySystemBars();
        android.widget.FrameLayout wrap = new android.widget.FrameLayout(this);
        wrap.setBackgroundColor(p.surface);
        ScrollView sv = new ScrollView(this);
        sv.setFillViewport(true);
        LinearLayout col = new LinearLayout(this);
        col.setOrientation(LinearLayout.VERTICAL);
        col.setPadding(dp(24), dp(48), dp(24), dp(32));
        col.setGravity(Gravity.CENTER_HORIZONTAL);

        ImageView logo = new ImageView(this);
        logo.setImageResource(R.mipmap.ic_launcher);
        col.addView(logo, new LinearLayout.LayoutParams(dp(96), dp(96)));

        TextView title = tv("靖妖傩舞", 30, p.onSurface, true);
        title.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams tlp = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        tlp.topMargin = dp(20);
        col.addView(title, tlp);

        TextView sub = tv("靖妖傩舞 · Root 安全清理", 14, p.onSurfaceVariant, false);
        sub.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams slp = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        slp.topMargin = dp(6);
        col.addView(sub, slp);

        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setBackground(round(p.surfaceContainerHigh, 24));
        card.setPadding(dp(20), dp(20), dp(20), dp(20));
        LinearLayout.LayoutParams clp = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        clp.topMargin = dp(28);
        col.addView(card, clp);

        addFeature(card, R.drawable.ic_shield, "先授权 Root 才能开始", "首次使用需要在 KernelSU / Magisk 管理器中允许本应用，未授权不会执行任何命令。");
        addFeature(card, R.drawable.ic_clean, "只清垃圾，不碰数据", "仅清理缓存、日志、回收站；游戏目录与系统核心应用已写死排除。");
        addFeature(card, R.drawable.ic_palette, "Material You 壁纸取色", "Android 12+ 配色强制取自系统壁纸（Monet 动态色）；Android 9–11 无动态取色接口，自动使用品牌青色。");

        final TextView status = tv("", 13, p.error, false);
        status.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams stlp = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        stlp.topMargin = dp(20);
        col.addView(status, stlp);

        final Button authBtn = m3Button("授权 Root 并开始", p.primary, p.onPrimary, false, 0, 0);
        LinearLayout.LayoutParams alp = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, dp(56));
        alp.topMargin = dp(16);
        col.addView(authBtn, alp);

        Button scopeBtn = m3Button("先看看清理范围", p.surface, p.primary, true, p.outlineVariant, 0);
        LinearLayout.LayoutParams scp = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, dp(52));
        scp.topMargin = dp(12);
        col.addView(scopeBtn, scp);

        TextView note = tv("授权后可在 KernelSU / Magisk 管理器随时撤回", 12, p.onSurfaceVariant, false);
        note.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams nlp = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        nlp.topMargin = dp(14);
        col.addView(note, nlp);

        sv.addView(col);
        wrap.addView(sv);
        setContentView(wrap);

        authBtn.setOnClickListener(new View.OnClickListener() {
            public void onClick(View v) {
                authBtn.setEnabled(false);
                authBtn.setText("正在请求 Root 授权…");
                status.setText("");
                new Thread(new Runnable() {
                    public void run() {
                        final String out = runRoot("id -u\n").trim();
                        ui.post(new Runnable() {
                            public void run() {
                                if (out.startsWith("0")) {
                                    onboarded = true;
                                    prefs.edit().putBoolean("onboarded", true).apply();
                                    rootOk = true;
                                    showMain(true);
                                    showSnack("Root 已授权，开始扫描");
                                } else {
                                    authBtn.setEnabled(true);
                                    authBtn.setText("重新授权");
                                    status.setText("未获得授权：请打开 KernelSU / Magisk 管理器 → 超级用户 → 打开「靖妖傩舞」开关，再点上方按钮重试");
                                }
                            }
                        });
                    }
                }).start();
            }
        });
        scopeBtn.setOnClickListener(new View.OnClickListener() {
            public void onClick(View v) {
                showScopeDialog();
            }
        });
    }

    private void addFeature(LinearLayout parent, int iconRes, String title, String desc) {
        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        LinearLayout.LayoutParams rlp = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        rlp.bottomMargin = dp(16);
        row.setLayoutParams(rlp);
        ImageView iv = iconView(iconRes, p.primary, 22);
        LinearLayout.LayoutParams ilp = new LinearLayout.LayoutParams(dp(22), dp(22));
        ilp.topMargin = dp(2);
        row.addView(iv, ilp);
        LinearLayout textCol = new LinearLayout(this);
        textCol.setOrientation(LinearLayout.VERTICAL);
        LinearLayout.LayoutParams tclp = new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f);
        tclp.leftMargin = dp(14);
        row.addView(textCol, tclp);
        textCol.addView(tv(title, 15, p.onSurface, true));
        TextView d = tv(desc, 13, p.onSurfaceVariant, false);
        d.setPadding(0, dp(2), 0, 0);
        textCol.addView(d);
        parent.addView(row);
    }

    private void showScopeDialog() {
        StringBuilder sb = new StringBuilder();
        for (int i = 1; i < CAT.length; i++) {
            sb.append("· ").append(CAT[i]).append("：").append(CAT_DESC[i]).append("\n");
        }
        AlertDialog.Builder b = new AlertDialog.Builder(this);
        b.setTitle("清理范围").setMessage(sb.toString().trim()).setPositiveButton("知道了", null);
        AlertDialog d = b.create();
        d.show();
        styleDialog(d);
    }

    private void styleDialog(AlertDialog d) {
        Window w = d.getWindow();
        if (w != null) w.setBackgroundDrawable(round(p.surfaceContainerHigh, 28));
        int tid = getResources().getIdentifier("alertTitle", "id", "android");
        TextView t = d.findViewById(tid);
        if (t != null) t.setTextColor(p.onSurface);
        TextView m = d.findViewById(android.R.id.message);
        if (m != null) m.setTextColor(p.onSurfaceVariant);
        Button bp = d.getButton(AlertDialog.BUTTON_POSITIVE);
        if (bp != null) bp.setTextColor(p.primary);
        Button bn = d.getButton(AlertDialog.BUTTON_NEGATIVE);
        if (bn != null) bn.setTextColor(p.onSurfaceVariant);
    }

    // ================= 主界面 =================
    private void showMain(boolean autoScan) {
        applySystemBars();
        android.widget.FrameLayout wrap = new android.widget.FrameLayout(this);
        wrap.setBackgroundColor(p.surface);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setLayoutParams(new android.widget.FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));

        // 顶部应用栏
        LinearLayout bar = new LinearLayout(this);
        bar.setOrientation(LinearLayout.HORIZONTAL);
        bar.setGravity(Gravity.CENTER_VERTICAL);
        bar.setPadding(dp(20), dp(14), dp(12), dp(8));
        TextView title = tv("靖妖傩舞", 22, p.onSurface, true);
        bar.addView(title, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        topScanBtn = m3Button("重新扫描", p.surfaceContainerHigh, p.primary, false, 0, R.drawable.ic_scan);
        topScanBtn.setPadding(dp(14), 0, dp(16), 0);
        topScanBtn.setTextSize(TypedValue.COMPLEX_UNIT_SP, 13);
        bar.addView(topScanBtn, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, dp(40)));
        root.addView(bar);

        ScrollView sv = new ScrollView(this);
        sv.setLayoutParams(new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f));
        LinearLayout col = new LinearLayout(this);
        col.setOrientation(LinearLayout.VERTICAL);
        col.setPadding(dp(16), dp(8), dp(16), dp(12));

        // 汇总卡片
        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setBackground(round(p.primaryContainer, 28));
        card.setPadding(dp(22), dp(20), dp(22), dp(20));
        col.addView(card, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
        card.addView(tv("可清理 ROM", 13, p.onPrimaryContainer, false));
        sumBig = tv("—", 34, p.onPrimaryContainer, true);
        sumBig.setPadding(0, dp(4), 0, dp(2));
        card.addView(sumBig);
        sumSub = tv("等待扫描", 13, p.onPrimaryContainer, false);
        card.addView(sumSub);
        prog = new ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal);
        prog.setIndeterminate(true);
        prog.setIndeterminateTintList(ColorStateList.valueOf(p.onPrimaryContainer));
        LinearLayout.LayoutParams plp = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, dp(4));
        plp.topMargin = dp(14);
        card.addView(prog, plp);
        prog.setVisibility(View.GONE);

        // 列表标题
        LinearLayout secRow = new LinearLayout(this);
        secRow.setOrientation(LinearLayout.HORIZONTAL);
        secRow.setGravity(Gravity.CENTER_VERTICAL);
        secRow.setPadding(dp(6), dp(10), dp(6), dp(8));
        TextView sec = tv("可清理项", 16, p.onSurface, true);
        secRow.addView(sec, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        emptyHint = tv("", 12, p.onSurfaceVariant, false);
        secRow.addView(emptyHint);
        col.addView(secRow);

        listBox = new LinearLayout(this);
        listBox.setOrientation(LinearLayout.VERTICAL);
        col.addView(listBox, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));

        sv.addView(col);
        root.addView(sv);

        // 消息条
        snackView = tv("", 13, p.inverseOnSurface, false);
        snackView.setBackground(round(p.inverseSurface, 12));
        snackView.setPadding(dp(16), dp(12), dp(16), dp(12));
        snackView.setVisibility(View.GONE);
        LinearLayout.LayoutParams snlp = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        snlp.setMargins(dp(16), 0, dp(16), dp(8));
        root.addView(snackView, snlp);

        // 底部操作栏
        LinearLayout bottom = new LinearLayout(this);
        bottom.setOrientation(LinearLayout.HORIZONTAL);
        bottom.setPadding(dp(16), dp(4), dp(16), dp(20));
        ramBtn = m3Button("清理 RAM", p.secondaryContainer, p.onSecondaryContainer, false, 0, R.drawable.ic_memory);
        LinearLayout.LayoutParams blp1 = new LinearLayout.LayoutParams(0, dp(52), 1f);
        blp1.rightMargin = dp(10);
        bottom.addView(ramBtn, blp1);
        cleanBtn = m3Button("清理所选", p.primary, p.onPrimary, false, 0, R.drawable.ic_trash);
        cleanBtn.setEnabled(false);
        cleanBtn.setAlpha(0.45f);
        bottom.addView(cleanBtn, new LinearLayout.LayoutParams(0, dp(52), 1.2f));
        root.addView(bottom);

        wrap.addView(root);
        setContentView(wrap);

        // 事件
        topScanBtn.setOnClickListener(new View.OnClickListener() {
            public void onClick(View v) { doScan(); }
        });
        cleanBtn.setOnClickListener(new View.OnClickListener() {
            public void onClick(View v) { confirmClean(); }
        });
        ramBtn.setOnClickListener(new View.OnClickListener() {
            public void onClick(View v) { doRamClean(); }
        });

        renderList();
        if (autoScan || !rootOk) checkRootAndScan(autoScan);
    }

    private void checkRootAndScan(final boolean scanAfter) {
        new Thread(new Runnable() {
            public void run() {
                final String out = runRoot("id -u\n").trim();
                ui.post(new Runnable() {
                    public void run() {
                        rootOk = out.startsWith("0");
                        if (rootOk) {
                            if (scanAfter) doScan();
                            else if (items.isEmpty()) doScan();
                        } else {
                            sumSub.setText("未获得 Root 授权，请在 KernelSU / Magisk 管理器中允许「靖妖傩舞」");
                            showSnack("Root 未授权，无法扫描");
                        }
                    }
                });
            }
        }).start();
    }

    // ================= 扫描 =================
    static final String SCAN_SCRIPT =
            "echo \"UID:$(id -u)\"\n" +
            "for d in /sdcard/Android/data/*/cache; do\n" +
            "  [ -d \"$d\" ] || continue\n" +
            "  case \"$d\" in *com.miHoYo.*|*com.tencent.tmgp.*|*com.netease.dwrg*) continue;; esac\n" +
            "  s=$(du -sk \"$d\" 2>/dev/null | cut -f1); [ -n \"$s\" ] && echo \"1|D|$s|$d\"\n" +
            "done\n" +
            "for d in /data/data/*/cache /data/data/*/code_cache; do\n" +
            "  [ -d \"$d\" ] || continue\n" +
            "  u=$(stat -c %u \"$d\" 2>/dev/null); [ -z \"$u\" ] && continue; [ \"$u\" -lt 10000 ] && continue\n" +
            "  s=$(du -sk \"$d\" 2>/dev/null | cut -f1); [ -n \"$s\" ] && echo \"2|D|$s|$d\"\n" +
            "done\n" +
            "for d in $(find /data/data -maxdepth 3 -type d \\( -name xlog -o -name logs -o -name log -o -name antdlog -o -name aloginstances -o -name tlog_v9 -o -name sofire_tmp -o -name crash -o -name crashlogs \\) 2>/dev/null); do\n" +
            "  s=$(du -sk \"$d\" 2>/dev/null | cut -f1); [ -n \"$s\" ] && echo \"3|D|$s|$d\"\n" +
            "done\n" +
            "for d in /sdcard/Android/data/com.heytap.market/files/pkg/instantinstall /sdcard/Android/data/com.heytap.market/files/tbl_video_cache; do\n" +
            "  [ -d \"$d\" ] || continue\n" +
            "  s=$(du -sk \"$d\" 2>/dev/null | cut -f1); [ -n \"$s\" ] && echo \"4|D|$s|$d\"\n" +
            "done\n" +
            "for d in /data/persist_log /data/oplus/psw/powermonitor_backup; do\n" +
            "  [ -d \"$d\" ] || continue\n" +
            "  s=$(du -sk \"$d\" 2>/dev/null | cut -f1); [ -n \"$s\" ] && echo \"5|D|$s|$d\"\n" +
            "done\n" +
            "for d in /sdcard/.FileManagerRecycler /sdcard/.SoundRecordRecycler; do\n" +
            "  [ -d \"$d\" ] || continue\n" +
            "  s=$(du -sk \"$d\" 2>/dev/null | cut -f1); [ -n \"$s\" ] && echo \"6|D|$s|$d\"\n" +
            "done\n" +
            "echo \"SCAN_DONE\"\n";

    private void doScan() {
        if (busy) return;
        busy = true;
        if (topScanBtn != null) topScanBtn.setEnabled(false);
        if (prog != null) prog.setVisibility(View.VISIBLE);
        sumSub.setText("正在统计缓存与日志…");
        new Thread(new Runnable() {
            public void run() {
                final String out = runRoot(SCAN_SCRIPT);
                ui.post(new Runnable() {
                    public void run() {
                        busy = false;
                        if (topScanBtn != null) topScanBtn.setEnabled(true);
                        if (prog != null) prog.setVisibility(View.GONE);
                        parseScan(out);
                    }
                });
            }
        }).start();
    }

    private void parseScan(String out) {
        items.clear();
        for (String line : out.split("\n")) {
            line = line.trim();
            if (line.isEmpty() || line.startsWith("UID:") || line.equals("SCAN_DONE")) continue;
            String[] sp = line.split("\\|", 4);
            if (sp.length < 4) continue;
            try {
                Item it = new Item();
                it.cat = Integer.parseInt(sp[0]);
                it.dir = "D".equals(sp[1]);
                it.kb = Long.parseLong(sp[2]);
                it.path = sp[3];
                if (it.kb < 1) continue;
                items.add(it);
            } catch (Exception ignore) {
            }
        }
        renderList();
        showSnack(items.isEmpty() ? "没有发现可清理项" : "扫描完成：找到 " + items.size() + " 项");
    }

    private void renderList() {
        if (listBox == null) return;
        listBox.removeAllViews();
        long total = 0;
        for (Item it : items) total += it.kb;
        if (sumBig != null) sumBig.setText(fmt(total));
        if (items.isEmpty()) {
            LinearLayout card = new LinearLayout(this);
            card.setOrientation(LinearLayout.VERTICAL);
            card.setBackground(round(p.surfaceContainerLow, 20));
            card.setPadding(dp(20), dp(24), dp(20), dp(24));
            card.addView(tv("暂无垃圾 🎉", 16, p.onSurface, true));
            TextView d = tv("点右上角「重新扫描」刷新，或先点下方「清理 RAM」。\n只清理缓存、日志与回收站，游戏和系统核心应用不会被触碰。", 13, p.onSurfaceVariant, false);
            d.setPadding(0, dp(6), 0, 0);
            card.addView(d);
            listBox.addView(card, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
            if (emptyHint != null) emptyHint.setText("0 项");
            updateSummary();
            return;
        }
        for (final Item it : items) {
            LinearLayout row = new LinearLayout(this);
            row.setOrientation(LinearLayout.HORIZONTAL);
            row.setGravity(Gravity.CENTER_VERTICAL);
            row.setBackground(round(p.surfaceContainerLow, 16));
            row.setPadding(dp(6), dp(10), dp(14), dp(10));
            LinearLayout.LayoutParams rlp = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
            rlp.bottomMargin = dp(8);
            row.setLayoutParams(rlp);

            CheckBox cb = new CheckBox(this);
            cb.setChecked(true);
            cb.setButtonTintList(tint(p.primary, p.outline));
            cb.setPadding(0, 0, 0, 0);
            row.addView(cb, new LinearLayout.LayoutParams(dp(42), dp(42)));
            it.box = cb;

            LinearLayout col = new LinearLayout(this);
            col.setOrientation(LinearLayout.VERTICAL);
            LinearLayout.LayoutParams clp = new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f);
            clp.leftMargin = dp(4);
            row.addView(col, clp);

            String name = it.cat < CAT.length ? CAT[it.cat] : "其他";
            col.addView(tv(name + " · " + appOf(it.path), 15, p.onSurface, true));
            TextView pathTv = tv(it.path, 11, p.onSurfaceVariant, false);
            pathTv.setSingleLine(true);
            pathTv.setEllipsize(TextUtils.TruncateAt.MIDDLE);
            pathTv.setPadding(0, dp(2), 0, dp(4));
            col.addView(pathTv);

            LinearLayout foot = new LinearLayout(this);
            foot.setOrientation(LinearLayout.HORIZONTAL);
            foot.setGravity(Gravity.CENTER_VERTICAL);
            foot.addView(tv(fmt(it.kb), 13, p.primary, true));
            TextView desc = tv("  ·  " + CAT_DESC[it.cat], 11, p.onSurfaceVariant, false);
            desc.setSingleLine(true);
            desc.setEllipsize(TextUtils.TruncateAt.END);
            foot.addView(desc, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
            col.addView(foot);

            cb.setOnCheckedChangeListener(new android.widget.CompoundButton.OnCheckedChangeListener() {
                public void onCheckedChanged(android.widget.CompoundButton b, boolean checked) {
                    updateSummary();
                }
            });
            listBox.addView(row);
        }
        if (emptyHint != null) emptyHint.setText(items.size() + " 项");
        updateSummary();
    }

    private void updateSummary() {
        long total = 0, sel = 0;
        int selN = 0;
        for (Item it : items) {
            total += it.kb;
            if (it.box != null && it.box.isChecked()) {
                sel += it.kb;
                selN++;
            }
        }
        if (sumBig != null) sumBig.setText(fmt(total));
        if (sumSub != null) sumSub.setText("共 " + items.size() + " 项 · 已选 " + selN + " 项 · 约 " + fmt(sel));
        if (cleanBtn != null) {
            cleanBtn.setText("清理所选" + (selN > 0 ? " (" + selN + ")" : ""));
            cleanBtn.setEnabled(selN > 0 && !busy);
            cleanBtn.setAlpha(selN > 0 && !busy ? 1f : 0.45f);
        }
    }

    private static String appOf(String path) {
        String[] segs = path.split("/");
        for (int i = 0; i < segs.length; i++) {
            if (segs[i].equals("data") && i + 2 < segs.length && segs[i + 1].equals("data")) return segs[i + 2];
            if (segs[i].equals("Android") && i + 3 < segs.length && segs[i + 1].equals("data")) return segs[i + 2];
        }
        return segs.length > 0 ? segs[segs.length - 1] : path;
    }

    private static String fmt(long kb) {
        if (kb >= 1048576L) return String.format("%.2f GB", kb / 1048576.0);
        if (kb >= 1024L) return String.format("%.1f MB", kb / 1024.0);
        return kb + " KB";
    }

    // ================= 清理 =================
    private void confirmClean() {
        if (busy) return;
        final List<Item> sel = new ArrayList<Item>();
        long total = 0;
        for (Item it : items) {
            if (it.box != null && it.box.isChecked()) {
                sel.add(it);
                total += it.kb;
            }
        }
        if (sel.isEmpty()) return;
        final long totalF = total;
        // 按类别汇总，逐条告知用户清理的是什么、有什么用
        StringBuilder msg = new StringBuilder();
        msg.append("将清空以下所选目录内的文件并保留目录本身：\n\n");
        for (int c = 1; c < CAT.length; c++) {
            int n = 0;
            long kb = 0;
            for (Item it : sel) {
                if (it.cat == c) {
                    n++;
                    kb += it.kb;
                }
            }
            if (n == 0) continue;
            msg.append("· ").append(CAT[c]).append("（").append(n).append(" 项，").append(fmt(kb)).append("）\n  ")
               .append(CAT_DESC[c]).append("\n");
        }
        msg.append("\n预计释放约 ").append(fmt(total)).append("。\n不涉及游戏目录、系统核心应用缓存和 dalvik-cache。");
        AlertDialog.Builder b = new AlertDialog.Builder(this);
        b.setTitle("清理 " + sel.size() + " 项")
                .setMessage(msg.toString())
                .setNegativeButton("取消", null)
                .setPositiveButton("清理", new DialogInterface.OnClickListener() {
                    public void onClick(DialogInterface d, int w) {
                        doClean(sel, totalF);
                    }
                });
        AlertDialog d = b.create();
        d.show();
        styleDialog(d);
    }

    private void doClean(final List<Item> sel, final long expectKb) {
        busy = true;
        if (cleanBtn != null) cleanBtn.setEnabled(false);
        if (topScanBtn != null) topScanBtn.setEnabled(false);
        if (prog != null) prog.setVisibility(View.VISIBLE);
        if (sumSub != null) sumSub.setText("正在清理 " + sel.size() + " 项…");
        new Thread(new Runnable() {
            public void run() {
                StringBuilder sb = new StringBuilder();
                for (Item it : sel) {
                    String q = q(it.path);
                    if (it.dir) {
                        sb.append("rm -rf ").append(q).append("/* ").append(q)
                          .append("/.[!.]* ").append(q).append("/..?* 2>/dev/null\n");
                    } else {
                        sb.append("rm -f ").append(q).append(" 2>/dev/null\n");
                    }
                }
                sb.append("echo CLEAN_DONE\n");
                final String out = runRoot(sb.toString());
                final boolean ok = out.contains("CLEAN_DONE");
                final String rescan = runRoot(SCAN_SCRIPT);
                ui.post(new Runnable() {
                    public void run() {
                        busy = false;
                        if (topScanBtn != null) topScanBtn.setEnabled(true);
                        if (prog != null) prog.setVisibility(View.GONE);
                        parseScan(rescan);
                        showSnack(ok ? ("清理完成，预计释放 " + fmt(expectKb)) : ("清理返回异常：" + out.trim()));
                    }
                });
            }
        }).start();
    }

    // ================= RAM 清理 =================
    static final String RAM_SCRIPT =
            "echo \"BEFORE $(grep MemAvailable /proc/meminfo | awk '{print $2}')\"\n" +
            "am kill-all 2>/dev/null\n" +
            "sync\n" +
            "echo 3 > /proc/sys/vm/drop_caches 2>/dev/null\n" +
            "echo \"AFTER $(grep MemAvailable /proc/meminfo | awk '{print $2}')\"\n" +
            "echo RAM_DONE\n";

    private void doRamClean() {
        if (busy) return;
        busy = true;
        if (ramBtn != null) ramBtn.setEnabled(false);
        showSnack("正在结束后台进程并释放页缓存…");
        new Thread(new Runnable() {
            public void run() {
                final String out = runRoot(RAM_SCRIPT);
                ui.post(new Runnable() {
                    public void run() {
                        busy = false;
                        if (ramBtn != null) ramBtn.setEnabled(true);
                        long before = -1, after = -1;
                        for (String l : out.split("\n")) {
                            if (l.startsWith("BEFORE ")) before = parseLong(l.substring(7));
                            if (l.startsWith("AFTER ")) after = parseLong(l.substring(6));
                        }
                        if (before > 0 && after > 0) {
                            long d = after - before;
                            showSnack("可用 RAM " + (before / 1024) + " MB → " + (after / 1024) + " MB（+" + (d / 1024) + " MB）");
                        } else {
                            showSnack("RAM 清理返回：" + out.trim());
                        }
                    }
                });
            }
        }).start();
    }

    private static long parseLong(String s) {
        try {
            return Long.parseLong(s.trim());
        } catch (Exception e) {
            return -1;
        }
    }

    // ================= Root shell =================
    private static final String[] SU_PATHS = {
            "su", "/system/bin/su", "/system/xbin/su", "/product/bin/su", "/data/adb/ksu/bin/su", "/sbin/su"
    };

    private String runRoot(String script) {
        try {
            File f = new File(workDir, "task.sh");
            OutputStreamWriter w = new OutputStreamWriter(new FileOutputStream(f), "UTF-8");
            w.write("#!/system/bin/sh\n");
            w.write(script);
            w.close();
            String lastErr = "su not found";
            for (String su : SU_PATHS) {
                try {
                    ProcessBuilder pb = new ProcessBuilder(su, "-c", "sh " + f.getAbsolutePath());
                    pb.redirectErrorStream(true);
                    Process pr = pb.start();
                    BufferedReader br = new BufferedReader(new InputStreamReader(pr.getInputStream()));
                    StringBuilder sb = new StringBuilder();
                    String line;
                    while ((line = br.readLine()) != null) sb.append(line).append('\n');
                    pr.waitFor();
                    f.delete();
                    return sb.toString();
                } catch (Exception e) {
                    lastErr = e.getMessage();
                }
            }
            f.delete();
            return "ERR:" + lastErr;
        } catch (Exception e) {
            return "ERR:" + e.getMessage();
        }
    }

    private static String q(String s) {
        return "'" + s.replace("'", "'\\''") + "'";
    }
}
