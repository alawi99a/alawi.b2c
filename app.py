import streamlit as st
import json
import os
from datetime import datetime

# إعدادات الصفحة الأساسية
st.set_page_config(
    page_title="نظام ترويج وإدارة اشتراكات الإنترنت", 
    page_icon="🌐", 
    layout="wide"
)

# ملفات حفظ البيانات محلياً
ORDERS_FILE = "internet_orders.json"
REMINDERS_FILE = "call_reminders.json"

# دالة لتحميل البيانات
def load_data(file_path):
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

# دالة لحفظ البيانات
def save_data(file_path, data):
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# تحميل البيانات الحالية
orders = load_data(ORDERS_FILE)
reminders = load_data(REMINDERS_FILE)

# --- الهيدر الرئيسي ---
st.markdown("<h1 style='text-align: center; color: #0288d1;'>🌐 نظام ترويج وإدارة اشتراكات الإنترنت</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #555;'>متابعة طلبات المشتركين، البحث، وتذكير المواعيد</p>", unsafe_allow_html=True)
st.divider()

# --- 📊 لوحة الإحصائيات (Dashboard) ---
total_orders = len(orders)
pending_count = sum(1 for o in orders if o.get('status') == 'قيد الانتظار')
completed_count = sum(1 for o in orders if o.get('status') == 'مكتمل')
failed_count = sum(1 for o in orders if o.get('status') == 'فشل')

col_stat1, col_stat2, col_stat3, col_stat4 = st.columns(4)
col_stat1.metric(label="📦 إجمالي الطلبات", value=total_orders)
col_stat2.metric(label="🟡 قيد الانتظار", value=pending_count)
col_stat3.metric(label="🟢 طلبات مكتملة", value=completed_count)
col_stat4.metric(label="🔴 طلبات فاشلة / ملغاة", value=failed_count)

st.divider()

# --- التبويبات الرئيسية ---
tab1, tab2 = st.tabs(["📡 إدارة طلبات المشتركين", "📅 تذكير المواعيد والاتصال"])

# ---------------- Tab 1: إدارة طلبات المشتركين ----------------
with tab1:
    col_add, col_list = st.columns([1, 2])
    
    # ➕ نموذج إضافة طلب جديد
    with col_add:
        st.subheader("➕ إضافة مشترك جديد")
        with st.form("add_subscriber_form", clear_on_submit=True):
            customer_name = st.text_input("اسم المشترك 👤")
            customer_phone = st.text_input("رقم الهاتف 📞 (مثال: 0770XXXXXXX)")
            plan_type = st.selectbox("نوع الباقة / الاشتراك 📶", ["اشتراك منزلي عادي", "اشتراك سريع / VIP", "اشتراك شركات / أجهزة", "أخرى"])
            notes = st.text_area("تفاصيل وملاحظات إضافية 📝", placeholder="العنوان، رقم النانو، تفاصيل البرج...")
            
            submit_order = st.form_submit_button("إضافة الطلب للنظام 🚀", use_container_width=True)
            
            if submit_order:
                if customer_name.strip() and customer_phone.strip():
                    orders.append({
                        "id": len(orders) + 1,
                        "name": customer_name,
                        "phone": customer_phone,
                        "plan": plan_type,
                        "notes": notes,
                        "status": "قيد الانتظار",
                        "date": str(datetime.now().strftime("%Y-%m-%d %H:%M"))
                    })
                    save_data(ORDERS_FILE, orders)
                    st.success(f"تم تسجيل طلب {customer_name} بنجاح (قيد الانتظار) 🟡")
                    st.rerun()
                else:
                    st.warning("يرجى إدخال اسم المشترك ورقم الهاتف على الأقل.")

    # 📋 عرض الطلبات مع خيار البحث والمسح
    with col_list:
        st.subheader("📋 قائمة طلبات المشتركين")
        
        # 🔍 مربع البحث السريع
        search_query = st.text_input("🔍 بحث عن مشترك (بالاسم أو برقم الهاتف):", placeholder="اكتب الاسم أو الرقم هنا...")
        
        if orders:
            # تصفية الطلبات حسب البحث
            filtered_orders = [
                (idx, o) for idx, o in enumerate(orders) 
                if search_query.lower() in o['name'].lower() or search_query in o['phone']
            ]
            
            if filtered_orders:
                for actual_idx, o in reversed(filtered_orders):
                    status = o.get('status', 'قيد الانتظار')
                    
                    if status == "مكتمل":
                        badge = "<span style='background-color: #2e7d32; color: white; padding: 5px 15px; border-radius: 15px; font-weight: bold;'>🟢 مكتمل</span>"
                    elif status == "فشل":
                        badge = "<span style='background-color: #c62828; color: white; padding: 5px 15px; border-radius: 15px; font-weight: bold;'>🔴 فشل</span>"
                    else:
                        badge = "<span style='background-color: #f57f17; color: white; padding: 5px 15px; border-radius: 15px; font-weight: bold;'>🟡 قيد الانتظار</span>"

                    with st.expander(f"طلب #{o['id']} | المشترك: {o['name']} — {status}", expanded=True):
                        st.markdown(f"**الحالة الحالية:** {badge}", unsafe_allow_html=True)
                        st.write(f"📞 **الهاتف:** {o['phone']}")
                        st.write(f"📶 **الباقة:** {o['plan']}")
                        if o.get('notes'):
                            st.write(f"📝 **الملاحظات:** {o['notes']}")
                        st.caption(f"تاريخ التسجيل: {o['date']}")
                        
                        # رابط الواتساب المباشر
                        phone_clean = o['phone'].replace(" ", "").replace("-", "")
                        if phone_clean.startswith("0"):
                            phone_clean = "964" + phone_clean[1:]
                        wa_url = f"https://wa.me/{phone_clean}"
                        st.link_button(f"💬 مراسلة {o['name']} عبر الواتساب", wa_url)
                        
                        st.markdown("---")
                        st.write("**تغيير حالة الطلب أو المسح:**")
                        c1, c2, c3, c4 = st.columns(4)
                        
                        with c1:
                            if st.button("🟢 مكتمل", key=f"done_{actual_idx}", use_container_width=True):
                                orders[actual_idx]['status'] = "مكتمل"
                                save_data(ORDERS_FILE, orders)
                                st.rerun()
                        with c2:
                            if st.button("🟡 قيد الانتظار", key=f"wait_{actual_idx}", use_container_width=True):
                                orders[actual_idx]['status'] = "قيد الانتظار"
                                save_data(ORDERS_FILE, orders)
                                st.rerun()
                        with c3:
                            if st.button("🔴 فشل", key=f"fail_{actual_idx}", use_container_width=True):
                                orders[actual_idx]['status'] = "فشل"
                                save_data(ORDERS_FILE, orders)
                                st.rerun()
                        with c4:
                            # 🗑️ زر المسح/الحذف
                            if st.button("🗑️ مسح الطلب", key=f"del_{actual_idx}", use_container_width=True):
                                orders.pop(actual_idx)
                                save_data(ORDERS_FILE, orders)
                                st.success("تم مسح الطلب بنجاح!")
                                st.rerun()
            else:
                st.warning("لا توجد نتائج تطابق بحثك.")
        else:
            st.info("لا توجد طلبات مشتركون مسجلة حالياً.")

# ---------------- Tab 2: تذكير المواعيد والاتصال ----------------
with tab2:
    col_rem_add, col_rem_list = st.columns([1, 2])
    
    with col_rem_add:
        st.subheader("📅 جدولة موعد اتصال جديد")
        with st.form("add_reminder_form", clear_on_submit=True):
            rem_name = st.text_input("اسم الشخص / المشترك المحتمل 👤")
            rem_phone = st.text_input("رقم الهاتف 📞")
            rem_date = st.date_input("تاريخ الاتصال والتذكير 📆", datetime.now())
            rem_notes = st.text_area("سبب الاتصال / ملاحظات 📌", placeholder="مثال: التذكير بالاشتراك، متابعة تفعيل الخدمة...")
            
            submit_rem = st.form_submit_button("حفظ الموعد 💾", use_container_width=True)
            
            if submit_rem:
                if rem_name.strip():
                    reminders.append({
                        "name": rem_name,
                        "phone": rem_phone,
                        "date": str(rem_date),
                        "notes": rem_notes
                    })
                    save_data(REMINDERS_FILE, reminders)
                    st.success(f"تم حفظ موعد الاتصال بـ {rem_name} في تاريخ {rem_date}!")
                    st.rerun()
                else:
                    st.warning("يرجى إدخال اسم الشخص.")

    with col_rem_list:
        st.subheader("🔔 جدول الاتصالات والمواعيد")
        today_str = str(datetime.now().date())
        
        if reminders:
            for r_idx, r in enumerate(reversed(reminders)):
                actual_r_idx = len(reminders) - 1 - r_idx
                is_today = (r["date"] == today_str)
                
                with st.container():
                    if is_today:
                        st.error(f"🚨 **[موعد الاتصال اليوم!]** \n\n 👤 **الاسم:** {r['name']} | 📞 **الهاتف:** {r['phone']} \n\n 📌 **الملاحظات:** {r['notes']}")
                    else:
                        st.info(f"📆 **تاريخ الاتصال:** {r['date']} \n\n 👤 **الاسم:** {r['name']} | 📞 **الهاتف:** {r['phone']} \n\n 📌 **الملاحظات:** {r['notes']}")
                    
                    # 🗑️ زر مسح الموعد
                    if st.button(f"🗑️ مسح الموعد ({r['name']})", key=f"del_rem_{actual_r_idx}"):
                        reminders.pop(actual_r_idx)
                        save_data(REMINDERS_FILE, reminders)
                        st.success("تم مسح الموعد!")
                        st.rerun()
                    st.divider()
        else:
            st.info("لا توجد مواعيد اتصالات مجدولة حالياً.")