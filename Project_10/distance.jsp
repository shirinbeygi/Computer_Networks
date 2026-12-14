<%@ page contentType="text/plain; charset=UTF-8" pageEncoding="UTF-8" %>
<%
    try {
        // URL مختصات از 
        double x1 = Double.parseDouble(request.getParameter("x1"));
        double y1 = Double.parseDouble(request.getParameter("y1"));
        double x2 = Double.parseDouble(request.getParameter("x2"));
        double y2 = Double.parseDouble(request.getParameter("y2"));

        // محاسبه فاصله
        double dx = x2 - x1;
        double dy = y2 - y1;
        double distance = Math.sqrt(dx * dx + dy * dy);

        // نمایش نتیجه
        out.println("Distance = " + distance);

    } catch (Exception e) {
        // وقتی مقداری وارد نشده یا عدد نیست
        out.println(".مقدار ورودی تعیین نشده است");
    }
%>
