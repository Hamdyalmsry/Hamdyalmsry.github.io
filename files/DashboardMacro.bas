REM =====================================================================
REM  DashboardMacro.bas
REM  لوحة متابعة مبيعات من داتا خام — ماكرو واحد — LibreOffice Calc 7.3
REM  بيقرا أول شيت فيه بيانات مبيعات، ويبني شيت جديد فيه:
REM    KPIs + ملخص مندوبين + ملخص شهور + ملخص فروع + ملخص منتجات
REM    + 3 شارتات (عمودي / خطي / دائري) + تنسيق كامل
REM  الأعمدة بتتعرّف من اسم العنوان مش من ترتيبها.
REM =====================================================================
Option Explicit

Global gSilent As Boolean
Global gLog As String
Global gOK As Boolean

REM ---------------------------- نقاط التشغيل ----------------------------

Sub BuildDashboard
    BuildDashboardFromDoc(ThisComponent, "")
End Sub

REM تشغيل من سطر الأوامر (اختباري): DASH_IN / DASH_OUT
Function RunHeadless As String
    Dim sIn As String, sOut As String
    sIn = Environ("DASH_IN")
    sOut = Environ("DASH_OUT")
    gSilent = True
    gLog = ""
    BuildDashboardFromPath(sIn, sOut)
    RunHeadless = gLog
End Function

Sub BuildDashboardFromPath(sPath As String, sOut As String)
    Dim oDesk As Object, oDoc As Object
    Dim aLoad(1) As New com.sun.star.beans.PropertyValue
    Dim aSave(0) As New com.sun.star.beans.PropertyValue
    oDesk = createUnoService("com.sun.star.frame.Desktop")
    aLoad(0).Name = "Hidden" : aLoad(0).Value = True
    aLoad(1).Name = "FilterName" : aLoad(1).Value = "CSV"
    Dim aOpt(0) As New com.sun.star.beans.PropertyValue
    aOpt(0).Name = "FilterOptions"
    aOpt(0).Value = "44,34,76,1,,0,false,true,true"
    Dim aAll(2) As New com.sun.star.beans.PropertyValue
    aAll(0) = aLoad(0) : aAll(1) = aLoad(1) : aAll(2) = aOpt(0)
    oDoc = oDesk.loadComponentFromURL(ConvertToURL(sPath), "_blank", 0, aAll())
    BuildDashboardFromDoc(oDoc, sOut)
    If gOK And Len(sOut) > 0 Then
        aSave(0).Name = "FilterName" : aSave(0).Value = "calc8"
        oDoc.storeToURL(ConvertToURL(sOut), aSave())
    ElseIf Not gOK Then
        gLog = gLog & "NOTE: البناء ما كمّلش — الملف مش بيتحفظ." & Chr(10)
    End If
    If Not gSilent Then oDoc.close(False)
End Sub

REM ---------------------------- رسائل ----------------------------

Sub Say(sMsg As String)
    gLog = gLog & sMsg & Chr(10)
    If Not gSilent Then MsgBox sMsg, 64, "لوحة المتابعة"
End Sub

Sub Fail(sMsg As String)
    gLog = gLog & "ERROR: " & sMsg & Chr(10)
    If Not gSilent Then
        MsgBox sMsg, 16, "لوحة المتابعة"
    End If
End Sub

REM ------------------------ تطبيع اسم العمود ------------------------

Function NormHdr(s As String) As String
    Dim s1 As String, i As Long, ch As String
    s1 = Trim(s)
    s1 = Replace(s1, "أ", "ا") : s1 = Replace(s1, "إ", "ا")
    s1 = Replace(s1, "آ", "ا") : s1 = Replace(s1, "ى", "ي")
    s1 = Replace(s1, "ة", "ه")
    s1 = Replace(s1, "ـ", "")
    s1 = Replace(s1, " ", "") : s1 = Replace(s1, "_", "")
    s1 = Replace(s1, "-", "") : s1 = Replace(s1, ".", "")
    s1 = Replace(s1, "ال", "")   REM بيشيل "ال" من أي مكان — كفاية للمطابقة
    s1 = LCase(s1)
    NormHdr = s1
End Function

REM بيرجع رقم العمود أو -1
Function FindCol(aHdr, sAliases As String) As Long
    Dim i As Long, j As Long, aA() As String, sH As String, sN As String
    aA = Split(sAliases, "|")
    For i = 0 To UBound(aHdr)
        sH = CStr(aHdr(i))
        If Len(Trim(sH)) > 0 Then
            sN = NormHdr(sH)
            For j = 0 To UBound(aA)
                If sN = NormHdr(aA(j)) Then
                    FindCol = i
                    Exit Function
                End If
            Next j
        End If
    Next i
    FindCol = -1
End Function

REM ---------------------------- أدوات أرقام ----------------------------

Function ToNum(v) As Double
    Dim s As String
    If IsNumeric(v) Then
        ToNum = CDbl(v)
    ElseIf IsDate(v) Then
        ToNum = 0
    Else
        s = CStr(v)
        s = Replace(s, ",", "") : s = Replace(s, " ", "")
        If IsNumeric(s) Then ToNum = CDbl(s) Else ToNum = 0
    End If
End Function

Function FmtKey(oDoc, sCode As String) As Long
    Dim oNF As Object, aLoc As New com.sun.star.lang.Locale, k As Long
    aLoc.Language = "en" : aLoc.Country = "US"
    oNF = oDoc.getNumberFormats()
    k = oNF.queryKey(sCode, aLoc, False)
    If k = -1 Then k = oNF.addNew(sCode, aLoc)
    FmtKey = k
End Function

REM التاريخ: نص ISO أو رقم سيريال → "yyyy-mm" + اسم الشهر
Function MonthKey(v) As String
    Dim d As Date, s As String
    If IsNumeric(v) Then
        If CDbl(v) > 20000 Then
            d = CDate(CDbl(v))
            MonthKey = Format(d, "yyyy-mm")
            Exit Function
        End If
    End If
    s = Trim(CStr(v))
    If Len(s) >= 7 And Mid(s, 5, 1) = "-" Then
        MonthKey = Left(s, 7)
    ElseIf IsDate(s) Then
        MonthKey = Format(CDate(s), "yyyy-mm")
    Else
        MonthKey = s
    End If
End Function

Function MonthNameAr(sKey As String) As String
    Dim aN As Variant, m As Long
    aN = Array("", "يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", _
               "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر")
    m = Val(Mid(sKey, 6, 2))
    If m >= 1 And m <= 12 Then
        MonthNameAr = aN(m) & " " & Left(sKey, 4)
    Else
        MonthNameAr = sKey
    End If
End Function

REM اسم الشهر بس من غير السنة — لتسميات الشارت الأفقية
Function MonthNameOnly(sKey As String) As String
    Dim s As String, k As Long
    s = MonthNameAr(sKey)
    k = InStr(s, " ")
    If k > 0 Then s = Left(s, k - 1)
    MonthNameOnly = s
End Function

REM ---------------------------- تجميع ----------------------------

REM بيرجع Array of Array(key, sum, qty, count)
Function GroupBy(data, iKey As Long, iVal As Long, iQty As Long, _
                 sKeyMode As String, bValFromQty As Boolean, iPrice As Long, _
                 iDateCol As Long) As Variant
    Dim nR As Long, r As Long, n As Long, i As Long, k As Long
    Dim aK() As String, aV() As Double, aQ() As Double, aC() As Double
    Dim sK As String, dV As Double, dQ As Double, bHasQ As Boolean
    nR = UBound(data)
    n = 0
    ReDim aK(0) : ReDim aV(0) : ReDim aQ(0) : ReDim aC(0)
    bHasQ = (iQty >= 0)
    For r = 1 To nR
        If Len(Trim(CStr(data(r)(iDateCol)))) = 0 Then
            sK = ""
        ElseIf sKeyMode = "month" Then
            sK = MonthKey(data(r)(iKey))
        Else
            sK = Trim(CStr(data(r)(iKey)))
        End If
        If Len(sK) > 0 Then
            If bValFromQty Then
                dV = ToNum(data(r)(iQty)) * ToNum(data(r)(iPrice))
            Else
                dV = ToNum(data(r)(iVal))
            End If
            If bHasQ Then dQ = ToNum(data(r)(iQty)) Else dQ = 0
            i = -1
            For k = 0 To n - 1
                If aK(k) = sK Then
                    i = k
                    Exit For
                End If
            Next k
            If i < 0 Then
                n = n + 1
                ReDim Preserve aK(n - 1) : ReDim Preserve aV(n - 1)
                ReDim Preserve aQ(n - 1) : ReDim Preserve aC(n - 1)
                i = n - 1
                aK(i) = sK
            End If
            aV(i) = aV(i) + dV
            aQ(i) = aQ(i) + dQ
            aC(i) = aC(i) + 1
        End If
    Next r
    Dim aOut() As Variant
    If n = 0 Then
        GroupBy = Array()
        Exit Function
    End If
    ReDim aOut(n - 1)
    For i = 0 To n - 1
        aOut(i) = Array(aK(i), aV(i), aQ(i), aC(i))
    Next i
    GroupBy = aOut
End Function

REM ترتيب صفوف التجميع: iCol=1 للمبيعات، bDesc=True تنازلي
Sub SortRows(a, iCol As Long, bDesc As Boolean)
    Dim i As Long, j As Long, t, n As Long
    n = UBound(a)
    For i = 0 To n - 1
        For j = 0 To n - 1 - i
            If (a(j)(iCol) < a(j + 1)(iCol)) = bDesc Then
                t = a(j) : a(j) = a(j + 1) : a(j + 1) = t
            End If
        Next j
    Next i
End Sub

REM ---------------------------- تنسيق خلايا ----------------------------

Sub SetBorder(oCell)
    Dim b As New com.sun.star.table.BorderLine
    Dim tb As New com.sun.star.table.TableBorder
    b.Color = RGB(217, 217, 217) : b.InnerLineWidth = 0 : b.OuterLineWidth = 20
    tb.TopLine = b : tb.BottomLine = b : tb.LeftLine = b : tb.RightLine = b
    tb.IsTopLineValid = True : tb.IsBottomLineValid = True
    tb.IsLeftLineValid = True : tb.IsRightLineValid = True
    oCell.TableBorder = tb
End Sub

Sub HeadStyle(oCell, nBack As Long, nFore As Long)
    oCell.CellBackColor = nBack
    oCell.CharColor = nFore
    oCell.CharWeight = com.sun.star.awt.FontWeight.BOLD
    oCell.CharHeight = 10.5
    oCell.HoriJustify = com.sun.star.table.CellHoriJustify.CENTER
    oCell.VertJustify = com.sun.star.table.CellVertJustify.CENTER
End Sub

REM ---------------------------- إحداثيات ----------------------------

Function RowY(oSh, nRow As Long) As Long
    Dim i As Long, y As Long
    y = 0
    For i = 0 To nRow - 1
        y = y + oSh.getRows().getByIndex(i).Height
    Next i
    RowY = y
End Function

Function ColX(oSh, nCol As Long) As Long
    Dim i As Long, x As Long
    x = 0
    For i = 0 To nCol - 1
        x = x + oSh.getColumns().getByIndex(i).Width
    Next i
    ColX = x
End Function

REM ---------------------------- كتابة ----------------------------

Sub WT(oSh, r As Long, c As Long, s As String)
    Dim oC As Object
    oC = oSh.getCellByPosition(c, r)
    oC.setString(s)
End Sub

Sub WN(oSh, r As Long, c As Long, d As Double)
    oSh.getCellByPosition(c, r).setValue(d)
End Sub

Sub WEmpty(oSh, r As Long, c As Long)
    oSh.getCellByPosition(c, r).setString("")
End Sub

REM ---------------------------- شارت ----------------------------

Sub MakeChart(oDoc, oSh, sName As String, sType As String, _
              nSheetIdx As Long, rHdr As Long, rLast As Long, _
              nX As Long, nY As Long, nW As Long, nH As Long, sTitle As String)
    Dim oRect As New com.sun.star.awt.Rectangle
    Dim aRanges(0) As New com.sun.star.table.CellRangeAddress
    Dim oCh As Object, oCD As Object, oDg As Object

    oRect.X = nX : oRect.Y = nY : oRect.Width = nW : oRect.Height = nH
    aRanges(0).Sheet = nSheetIdx
    aRanges(0).StartColumn = 0 : aRanges(0).EndColumn = 1
    aRanges(0).StartRow = rHdr : aRanges(0).EndRow = rLast

    Select Case sType
        Case "bar" : oCh = oDoc.createInstance("com.sun.star.chart.BarChart")
        Case "line" : oCh = oDoc.createInstance("com.sun.star.chart.LineChart")
        Case "pie" : oCh = oDoc.createInstance("com.sun.star.chart.PieChart")
    End Select

    oSh.getCharts().addNewByName(sName, oRect, aRanges(), True, True)
    oCD = oSh.getCharts().getByName(sName).getEmbeddedObject()

    Select Case sType
        Case "bar" : oDg = oCD.createInstance("com.sun.star.chart.BarDiagram")
        Case "line" : oDg = oCD.createInstance("com.sun.star.chart.LineDiagram")
        Case "pie" : oDg = oCD.createInstance("com.sun.star.chart.PieDiagram")
    End Select

    On Error Resume Next
    oCD.Diagram = oDg
    oCD.HasMainTitle = True
    oCD.Title.String = sTitle
    oCD.HasSubTitle = False
    oCD.HasLegend = (sType = "pie")
    oCD.DataRowSource = com.sun.star.chart.ChartDataRowSource.COLUMNS
    If sType = "bar" Then
        oCD.Diagram.Vertical = True
        oCD.Diagram.Stacked = False
        oCD.Diagram.Deep = False
        oCD.Diagram.DataCaption = com.sun.star.chart.ChartDataCaption.VALUE
    ElseIf sType = "line" Then
        REM الشهور على المحور الأفقي والقيم على الرأسي
        oDg.Vertical = False
        oDg.SymbolType = com.sun.star.chart.ChartSymbolType.SYMBOL0
    End If
    oCD.Diagram = oDg
    If sType = "line" Then
        REM تسميات الشهور أفقية وبخط أصغر عشان الست شهور يبانوا كاملين
        Dim oD2 As Object, oCS As Variant, oAx As Object
        oD2 = oCD.getFirstDiagram()
        oCS = oD2.getCoordinateSystems()
        oAx = oCS(0).getAxisByDimension(0, 0)
        oAx.setPropertyValue("CharHeight", 8.0)
    End If
    If Err <> 0 Then
        gLog = gLog & "WARN chart " & sName & " (" & sType & "): Err " & Err & " " & Error$ & Chr(10)
        Err = 0
    End If
    On Error Goto 0
End Sub

REM ---------------------------- بلوك جدول ----------------------------

Sub BlockWrite(oDoc, oSh, rTitle As Long, sTitle As String, sFirstHdr As String, _
               aRows, bGrowth As Boolean, dTot As Double, _
               nF1 As Long, nF2 As Long, nF3 As Long, nNavy As Long, nLight As Long, nGold As Long)
    Dim i As Long, j2 As Long, r As Long, rH As Long, n As Long, oC As Object, oRng As Object
    Dim dPrev As Double, dGrow As Double
    n = UBound(aRows)
    oRng = oSh.getCellRangeByPosition(0, rTitle, 5, rTitle)
    oRng.merge(True)
    oC = oSh.getCellByPosition(0, rTitle)
    oC.setString(sTitle)
    oC.CellBackColor = nGold
    oC.CharColor = nNavy
    oC.CharWeight = com.sun.star.awt.FontWeight.BOLD
    oC.CharHeight = 11.5
    oC.VertJustify = com.sun.star.table.CellVertJustify.CENTER
    oSh.getRows().getByIndex(rTitle).Height = 700

    rH = rTitle + 1
    WT(oSh, rH, 0, sFirstHdr)
    WT(oSh, rH, 1, "المبيعات")
    WT(oSh, rH, 2, "الكمية")
    WT(oSh, rH, 3, "عدد الفواتير")
    WT(oSh, rH, 4, "نسبة من الإجمالي")
    If bGrowth Then WT(oSh, rH, 5, "نمو شهري")
    For i = 0 To IIf(bGrowth, 5, 4)
        oC = oSh.getCellByPosition(i, rH)
        HeadStyle(oC, nNavy, RGB(255, 255, 255))
        SetBorder(oC)
    Next i
    oSh.getRows().getByIndex(rH).Height = 550

    For i = 0 To n
        r = rH + 1 + i
        WT(oSh, r, 0, CStr(aRows(i)(0)))
        WN(oSh, r, 1, CDbl(aRows(i)(1)))
        WN(oSh, r, 2, CDbl(aRows(i)(2)))
        WN(oSh, r, 3, CDbl(aRows(i)(3)))
        WN(oSh, r, 4, CDbl(aRows(i)(1)) / dTot)
        If bGrowth Then
            If i = 0 Then
                WEmpty(oSh, r, 5)
            Else
                dPrev = CDbl(aRows(i - 1)(1))
                If dPrev <> 0 Then WN(oSh, r, 5, (CDbl(aRows(i)(1)) - dPrev) / dPrev)
            End If
        End If
        For j2 = 0 To IIf(bGrowth, 5, 4)
            oC = oSh.getCellByPosition(j2, r)
            oC.NumberFormat = nF1
            If j2 >= 2 Then oC.NumberFormat = nF2
            If j2 = 4 Then oC.NumberFormat = nF3
            If j2 = 5 Then oC.NumberFormat = nF3
            oC.CharHeight = 10.5
            If j2 > 0 Then oC.HoriJustify = com.sun.star.table.CellHoriJustify.RIGHT
            If (i Mod 2) = 0 Then oC.CellBackColor = RGB(255, 255, 255) Else oC.CellBackColor = nLight
            SetBorder(oC)
        Next j2
        oSh.getRows().getByIndex(r).Height = 540
    Next i

    r = rH + 1 + n + 1
    WT(oSh, r, 0, "الإجمالي")
    WN(oSh, r, 1, dTot)
    Dim dQ As Double, dC As Double
    dQ = 0 : dC = 0
    For i = 0 To n
        dQ = dQ + CDbl(aRows(i)(2))
        dC = dC + CDbl(aRows(i)(3))
    Next i
    WN(oSh, r, 2, dQ) : WN(oSh, r, 3, dC) : WN(oSh, r, 4, 1)
    For j2 = 0 To 4
        oC = oSh.getCellByPosition(j2, r)
        oC.CharWeight = com.sun.star.awt.FontWeight.BOLD
        oC.CharColor = nNavy
        oC.CellBackColor = nGold
        oC.CharHeight = 10.5
        oC.NumberFormat = nF1
        If j2 >= 2 Then oC.NumberFormat = nF2
        If j2 = 4 Then oC.NumberFormat = nF3
        If j2 > 0 Then oC.HoriJustify = com.sun.star.table.CellHoriJustify.RIGHT
        SetBorder(oC)
    Next j2
    oSh.getRows().getByIndex(r).Height = 520
End Sub

REM ---------------------------- كارت KPI ----------------------------

Sub Kpi(oSh, r As Long, c As Long, sLbl As String, vVal, bNum As Boolean, _
        nFmt As Long, nNavy As Long, nLight As Long)
    Dim oC As Object
    oSh.getCellRangeByPosition(c, r, c + 1, r).merge(True)
    oSh.getCellRangeByPosition(c, r + 1, c + 1, r + 1).merge(True)
    oC = oSh.getCellByPosition(c, r)
    oC.setString(sLbl)
    oC.CellBackColor = nLight
    oC.CharColor = RGB(89, 89, 89)
    oC.CharHeight = 9.5
    oC.HoriJustify = com.sun.star.table.CellHoriJustify.CENTER
    oC.VertJustify = com.sun.star.table.CellVertJustify.CENTER
    oC = oSh.getCellByPosition(c, r + 1)
    If bNum Then
        oC.setValue(CDbl(vVal))
        oC.NumberFormat = nFmt
    Else
        oC.setString(CStr(vVal))
    End If
    oC.CellBackColor = nLight
    oC.CharColor = nNavy
    oC.CharWeight = com.sun.star.awt.FontWeight.BOLD
    If bNum Then
        oC.CharHeight = 15
    Else
        oC.CharHeight = 11.5
    End If
    oC.HoriJustify = com.sun.star.table.CellHoriJustify.CENTER
    oC.VertJustify = com.sun.star.table.CellVertJustify.CENTER
    SetBorder(oSh.getCellRangeByPosition(c, r, c + 1, r + 1))
    oSh.getRows().getByIndex(r).Height = 480
    oSh.getRows().getByIndex(r + 1).Height = 900
End Sub

REM ====================================================================
REM                          البناء الأساسي
REM ====================================================================
Sub BuildDashboardFromDoc(oDoc, sOut As String)
    On Error Goto Handler
    Dim oSheets As Object, oSrc As Object, oCur As Object, oSh As Object, oC As Object
    Dim data As Variant, aHdrArr() As String
    Dim iDate As Long, iBr As Long, iRep As Long, iProd As Long
    Dim iQty As Long, iPrice As Long, iTot As Long, iMon As Long
    Dim rLast As Long, cLast As Long, i As Long, j As Long
    Dim sMiss As String, sName As String
    Dim aReps, aMonths, aBrs, aProds
    Dim dTot As Double, dQty As Double, nRows As Long
    Dim nNavy As Long, nGold As Long, nLight As Long, nWhite As Long
    Dim nF0 As Long, nF2 As Long, nF3 As Long
    Dim rT As Long, rT1 As Long, rLastData As Long, nBase As Long, nX As Long
    Dim sBestMonth As String, sBestRep As String, sBestBr As String, sBestProd As String
    Dim dBest As Double

    gOK = False
    If IsNull(oDoc) Then
        Fail "مفيش مستند مفتوح."
        Exit Sub
    End If
    If Not oDoc.supportsService("com.sun.star.sheet.SpreadsheetDocument") Then
        Fail "المستند المفتوح مش ملف جداول (Calc/Excel)."
        Exit Sub
    End If

    oSheets = oDoc.getSheets()
    oSrc = oSheets.getByIndex(0)
    oCur = oSrc.createCursor()
    oCur.gotoEndOfUsedArea(False)
    rLast = oCur.RangeAddress.EndRow
    cLast = oCur.RangeAddress.EndColumn
    If rLast < 3 Then
        Fail "الشيت «" & oSrc.getName() & "» فيه " & (rLast + 1) & " صف بس. مفيش داتا كفاية."
        Exit Sub
    End If

    data = oSrc.getCellRangeByPosition(0, 0, cLast, rLast).getDataArray()
    ReDim aHdrArr(cLast)
    For i = 0 To cLast
        aHdrArr(i) = Trim(CStr(data(0)(i)))
    Next i

    iDate = FindCol(aHdrArr, "التاريخ|تاريخ|date|invoice date|day")
    iBr = FindCol(aHdrArr, "الفرع|فرع|branch|store")
    iRep = FindCol(aHdrArr, "المندوب|مندوب|البائع|بائع|rep|sales rep|salesman")
    iProd = FindCol(aHdrArr, "المنتج|منتج|الصنف|صنف|product|item|sku")
    iQty = FindCol(aHdrArr, "الكمية|كمية|qty|quantity|units")
    iPrice = FindCol(aHdrArr, "سعر الوحدة|السعر|سعر|price|unit price")
    iTot = FindCol(aHdrArr, "الإجمالي|الاجمالي|إجمالي|اجمالي|total|amount|value|القيمة")

    If iDate < 0 Then sMiss = sMiss & "- التاريخ" & Chr(10)
    If iBr < 0 Then sMiss = sMiss & "- الفرع" & Chr(10)
    If iRep < 0 Then sMiss = sMiss & "- المندوب" & Chr(10)
    If iProd < 0 Then sMiss = sMiss & "- المنتج" & Chr(10)
    If iQty < 0 Then sMiss = sMiss & "- الكمية" & Chr(10)
    If iPrice < 0 And iTot < 0 Then sMiss = sMiss & "- سعر الوحدة أو الإجمالي" & Chr(10)
    If Len(sMiss) > 0 Then
        Fail "الأعمدة دي مش موجودة في الشيت:" & Chr(10) & sMiss & Chr(10) & _
             "العناوين اللي لقيتها: " & Join(aHdrArr, " | ")
        Exit Sub
    End If

    Dim bCalc As Boolean
    bCalc = (iTot < 0)
    If bCalc Then
        gLog = gLog & "NOTE: مفيش عمود إجمالي — اتحسب من الكمية × سعر الوحدة" & Chr(10)
    End If

    aReps = GroupBy(data, iRep, iTot, iQty, "", bCalc, iPrice, iDate)
    aMonths = GroupBy(data, iDate, iTot, iQty, "month", bCalc, iPrice, iDate)
    aBrs = GroupBy(data, iBr, iTot, iQty, "", bCalc, iPrice, iDate)
    aProds = GroupBy(data, iProd, iTot, iQty, "", bCalc, iPrice, iDate)
    If UBound(aReps) < 0 Then
        Fail "مفيش صفوف بيانات صالحة بعد قراءة الشيت."
        Exit Sub
    End If

    SortRows(aReps, 1, True)
    SortRows(aBrs, 1, True)
    SortRows(aProds, 1, True)
    SortRows(aMonths, 0, False)
    For i = 0 To UBound(aMonths)
        aMonths(i) = Array(MonthNameOnly(CStr(aMonths(i)(0))), aMonths(i)(1), aMonths(i)(2), aMonths(i)(3))
    Next i

    dTot = 0 : dQty = 0
    For i = 0 To UBound(aMonths)
        dTot = dTot + CDbl(aMonths(i)(1))
        dQty = dQty + CDbl(aMonths(i)(2))
    Next i
    nRows = 0
    For i = 0 To UBound(aReps)
        nRows = nRows + CLng(aReps(i)(3))
    Next i

    dBest = -1
    For i = 0 To UBound(aMonths)
        If CDbl(aMonths(i)(1)) > dBest Then dBest = CDbl(aMonths(i)(1)) : sBestMonth = CStr(aMonths(i)(0))
    Next i
    sBestRep = CStr(aReps(0)(0))
    sBestBr = CStr(aBrs(0)(0))
    sBestProd = CStr(aProds(0)(0))

    nNavy = RGB(31, 56, 100) : nGold = RGB(255, 192, 0)
    nLight = RGB(242, 245, 250) : nWhite = RGB(255, 255, 255)
    nF0 = FmtKey(oDoc, "#,##0")
    nF2 = FmtKey(oDoc, "#,##0")
    nF3 = FmtKey(oDoc, "0.0%")

    sName = "لوحة المتابعة"
    If oSheets.hasByName(sName) Then oSheets.removeByName(sName)
    oSheets.insertNewByName(sName, 0)
    oSh = oSheets.getByName(sName)

    oSh.getColumns().getByIndex(0).Width = 5400
    oSh.getColumns().getByIndex(1).Width = 3100
    oSh.getColumns().getByIndex(2).Width = 3200
    oSh.getColumns().getByIndex(3).Width = 3200
    oSh.getColumns().getByIndex(4).Width = 3700
    oSh.getColumns().getByIndex(5).Width = 3400
    For i = 6 To 7
        oSh.getColumns().getByIndex(i).Width = 3600
    Next i

    REM العنوان
    oSh.getCellRangeByPosition(0, 0, 7, 0).merge(True)
    oC = oSh.getCellByPosition(0, 0)
    oC.setString("لوحة متابعة المبيعات — شركة توزيع")
    oC.CellBackColor = nNavy
    oC.CharColor = nWhite
    oC.CharWeight = com.sun.star.awt.FontWeight.BOLD
    oC.CharHeight = 18
    oC.HoriJustify = com.sun.star.table.CellHoriJustify.RIGHT
    oC.VertJustify = com.sun.star.table.CellVertJustify.CENTER
    oSh.getRows().getByIndex(0).Height = 1150

    oSh.getCellRangeByPosition(0, 1, 7, 1).merge(True)
    oC = oSh.getCellByPosition(0, 1)
    oC.setString("الفترة " & CStr(aMonths(0)(0)) & " → " & _
                 CStr(aMonths(UBound(aMonths))(0)) & _
                 "   |   " & nRows & " فاتورة   |   " & (UBound(aReps) + 1) & " مندوب   |   " & _
                 (UBound(aBrs) + 1) & " فروع   |   " & (UBound(aProds) + 1) & " منتج")
    oC.CharColor = RGB(89, 89, 89)
    oC.CharHeight = 10
    oC.HoriJustify = com.sun.star.table.CellHoriJustify.RIGHT
    oC.VertJustify = com.sun.star.table.CellVertJustify.CENTER
    oSh.getRows().getByIndex(1).Height = 600
    oSh.getRows().getByIndex(2).Height = 300

    REM KPIs
    Kpi(oSh, 3, 0, "إجمالي المبيعات (ج.م)", dTot, True, nF0, nNavy, nLight)
    Kpi(oSh, 3, 2, "إجمالي الكمية المباعة", dQty, True, nF2, nNavy, nLight)
    Kpi(oSh, 3, 4, "عدد الفواتير", nRows, True, nF2, nNavy, nLight)
    Kpi(oSh, 3, 6, "متوسط قيمة الفاتورة", dTot / nRows, True, nF0, nNavy, nLight)
    oSh.getRows().getByIndex(5).Height = 300
    Kpi(oSh, 6, 0, "أفضل شهر", sBestMonth, False, 0, nNavy, nLight)
    Kpi(oSh, 6, 2, "أفضل مندوب", sBestRep, False, 0, nNavy, nLight)
    Kpi(oSh, 6, 4, "أفضل فرع", sBestBr, False, 0, nNavy, nLight)
    Kpi(oSh, 6, 6, "أفضل منتج", sBestProd, False, 0, nNavy, nLight)
    oSh.getRows().getByIndex(8).Height = 350

    REM الجداول
    rT1 = 9
    BlockWrite(oDoc, oSh, rT1, "ملخص المندوبين", "المندوب", aReps, False, dTot, nF0, nF2, nF3, nNavy, nLight, nGold)
    rT = rT1 + UBound(aReps) + 6
    BlockWrite(oDoc, oSh, rT, "ملخص الشهور", "الشهر", aMonths, True, dTot, nF0, nF2, nF3, nNavy, nLight, nGold)
    Dim rT2 As Long, rT3 As Long, rT4 As Long
    rT2 = rT
    rT = rT2 + UBound(aMonths) + 6
    BlockWrite(oDoc, oSh, rT, "ملخص الفروع", "الفرع", aBrs, False, dTot, nF0, nF2, nF3, nNavy, nLight, nGold)
    rT3 = rT
    rT = rT3 + UBound(aBrs) + 6
    BlockWrite(oDoc, oSh, rT, "ملخص المنتجات", "المنتج", aProds, False, dTot, nF0, nF2, nF3, nNavy, nLight, nGold)
    rT4 = rT

    REM الشارتات — 4 شارتات جنب الجداول
    nX = ColX(oSh, 6) + 200
    nBase = RowY(oSh, rT1)
    MakeChart(oDoc, oSh, "ChartReps", "bar", oSh.RangeAddress.Sheet, _
              rT1 + 1, rT1 + UBound(aReps) + 2, nX, nBase, 9800, 6800, "المبيعات حسب المندوب")
    MakeChart(oDoc, oSh, "ChartMonths", "line", oSh.RangeAddress.Sheet, _
              rT2 + 1, rT2 + UBound(aMonths) + 2, nX, nBase + 7100, 9800, 6800, "تطور المبيعات شهرياً")
    MakeChart(oDoc, oSh, "ChartBranches", "pie", oSh.RangeAddress.Sheet, _
              rT3 + 1, rT3 + UBound(aBrs) + 2, nX, nBase + 14200, 9800, 6800, "توزيع المبيعات على الفروع")
    MakeChart(oDoc, oSh, "ChartProducts", "bar", oSh.RangeAddress.Sheet, _
              rT4 + 1, rT4 + UBound(aProds) + 2, nX, nBase + 21300, 9800, 6800, "المبيعات حسب المنتج")

    REM ملاحظة المصدر
    Dim rNote As Long
    rNote = rT4 + UBound(aProds) + 5
    oSh.getCellRangeByPosition(0, rNote, 5, rNote).merge(True)
    oC = oSh.getCellByPosition(0, rNote)
    oC.setString("المصدر: شيت «" & oSrc.getName() & "» — " & nRows & " صف بيانات — كل الأرقام محسوبة بالماكرو من الداتا الخام")
    oC.CharColor = RGB(120, 120, 120)
    oC.CharHeight = 8.5
    oC.CharPosture = com.sun.star.awt.FontSlant.ITALIC

    On Error Resume Next
    Dim oFam As Object, oPS As Object
    oFam = oDoc.StyleFamilies.getByName("PageStyles")
    If oFam.hasByName("DashboardPage") Then oFam.removeByName("DashboardPage")
    oPS = oDoc.createInstance("com.sun.star.style.PageStyle")
    oFam.insertByName("DashboardPage", oPS)
    oPS.IsLandscape = True
    oPS.Width = 29700 : oPS.Height = 21000
    oPS.LeftMargin = 500 : oPS.RightMargin = 500
    oPS.TopMargin = 500 : oPS.BottomMargin = 500
    oPS.ScaleToPagesX = 1
    oPS.ScaleToPagesY = 1
    oSh.PageStyle = "DashboardPage"
    If Err <> 0 Then
        gLog = gLog & "WARN print setup: Err " & Err & " " & Error$ & Chr(10)
        Err = 0
    End If
    On Error Goto 0

    oSh.TabColor = nNavy

    On Error Resume Next
    If Not IsNull(oDoc.CurrentController) Then
        oDoc.CurrentController.setActiveSheet(oSh)
        oDoc.CurrentController.select(oSh.getCellByPosition(0, 0))
    End If
    If Err <> 0 Then Err = 0
    On Error Goto 0

    gOK = True
    Say "تم: شيت «" & sName & "» — " & nRows & " صف، إجمالي " & Format(dTot, "#,##0") & _
        " ج.م، " & (UBound(aReps) + 1) & " مندوب، " & (UBound(aBrs) + 1) & " فروع، " & _
        (UBound(aProds) + 1) & " منتج، 4 شارتات."
    Exit Sub
Handler:
    Fail "خطأ " & Err & ": " & Error$ & " — البناء وقف هنا"
End Sub

Function GetLog As String
    GetLog = gLog
End Function
